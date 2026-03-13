import maya.cmds as cmds
import math

def move_spider_in_city(group="spider", city_group="cityEnv", frame_start=0, frame_end=5000, speed=100):  # 原来是30，这里3倍
    # 获取city地图尺寸
    if not cmds.objExists(city_group):
        cmds.warning("请先创建城市组cityEnv！")
        return
    if not cmds.objExists(group):
        cmds.warning("请先生成蜘蛛组spider1！")
        return

    for attr in ["translateX", "translateY", "translateZ", "rotateY"]:
        cmds.cutKey(group, attribute=attr, clear=True)

    city_bbox = cmds.exactWorldBoundingBox(city_group)
    minx, miny, minz, maxx, maxy, maxz = city_bbox

    startX, startZ = 0, 0
    curX, curZ = startX, startZ
    curY = cmds.getAttr(group + ".translateY")

    dirs = [(0,1), (1,0), (0,-1), (-1,0)] # Z+, X+, Z-, X-
    dir_idx = 0
    block_size = 350  # 原来500，这里一半，和city2参数一致
    length = int((maxx-minx)//block_size)
    path = []
    steps = 1
    while steps <= length:
        for _ in range(2):
            dx, dz = dirs[dir_idx%4]
            for _ in range(steps):
                path.append((curX, curZ))
                curX += dx * block_size
                curZ += dz * block_size
            dir_idx += 1
        steps += 1

    frame = frame_start
    prevX, prevZ = startX, startZ
    prev_rot = 0
    for pt in path:
        x, z = pt
        dx, dz = x - prevX, z - prevZ
        if dx == 0 and dz == 0:
            continue
        angle = math.degrees(math.atan2(dx, dz))
        for t in range(15):
            rot = prev_rot + (angle-prev_rot)*(t/15.0)
            cmds.setKeyframe(group, attribute="rotateY", time=frame, value=rot)
            cmds.setKeyframe(group, attribute="translateX", time=frame, value=prevX)
            cmds.setKeyframe(group, attribute="translateZ", time=frame, value=prevZ)
            frame += 1
        # 每段的运动帧数speed改为90，block_size和城市一致
        for t in range(speed):
            fx = prevX + (x-prevX)*(t/speed)
            fz = prevZ + (z-prevZ)*(t/speed)
            cmds.setKeyframe(group, attribute="translateX", time=frame, value=fx)
            cmds.setKeyframe(group, attribute="translateZ", time=frame, value=fz)
            cmds.setKeyframe(group, attribute="rotateY", time=frame, value=angle)
            frame += 1
        prevX, prevZ = x, z
        prev_rot = angle
        if frame > frame_end:
            break

    for attr in ["translateX", "translateY", "translateZ", "rotateY"]:
        animCurves = cmds.listConnections(group + "." + attr, type="animCurve") or []
        for curve in animCurves:
            cmds.setAttr(curve + ".preInfinity", 3)
            cmds.setAttr(curve + ".postInfinity", 3)

    if not cmds.objExists("spiderCam"):
        cam, camShape = cmds.camera(name="spiderCam")
    else:
        cam = "spiderCam"
    cmds.parent(cam, group)
    cmds.setAttr(cam + ".translateZ", -60)  # 后方距离缩小一半
    cmds.setAttr(cam + ".translateY", 30)   # 略高也缩小一半
    cmds.setAttr(cam + ".rotateX", -15)
    print("spider以Z轴正向遍历cityEnv, 摄像机spiderCam已跟随蜘蛛！")

move_spider_in_city()
