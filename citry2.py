import maya.cmds as cmds
import random

def create_complex_city_env(
    group_name="cityEnv",
    block_num=6,                 # 一个方向10个街区
    block_size=350,               # 每街区100单位
    main_road_width=100,           # 主路宽
    side_road_width=70,           # 支路宽
    building_min=80, building_max=300,  # 建筑高度区间
    building_width=40,            # 建筑宽度
    buildings_per_block=4         # 每块建筑数
):
    # 清理旧场景
    if cmds.objExists(group_name):
        cmds.delete(group_name)
    env_group = cmds.group(empty=True, name=group_name)

    # 计算场景范围
    city_half = block_num * block_size / 2

    # 创建主十字路口道路（X/Y对称）
    main_roads = []
    for axis, width in [('x', main_road_width), ('z', main_road_width)]:
        length = block_num * block_size + 2 * block_size
        size = (length, 0.5, width) if axis == 'x' else (width, 0.5, length)
        name = f"mainRoad_{axis}"
        road = cmds.polyCube(w=size[0], h=size[1], d=size[2], name=name)[0]
        cmds.setAttr(f"{road}.translateY", 0.25)
        cmds.parent(road, env_group)
        main_roads.append(road)
    # 主十字路口点 (0, 0)

    # 生成东西向/南北向辅路
    side_roads = []
    for i in range(-block_num//2, block_num//2 + 1):
        if i == 0: continue # 跳过中心主路
        # 南北向
        road1 = cmds.polyCube(w=side_road_width, h=0.2, d=block_num*block_size+2*block_size, name=f"sideRoad_x_{i}")[0]
        cmds.setAttr(f"{road1}.translateX", i * block_size)
        cmds.setAttr(f"{road1}.translateY", 0.1)
        cmds.parent(road1, env_group)
        side_roads.append(road1)
        # 东西向
        road2 = cmds.polyCube(w=block_num*block_size+2*block_size, h=0.2, d=side_road_width, name=f"sideRoad_z_{i}")[0]
        cmds.setAttr(f"{road2}.translateZ", i * block_size)
        cmds.setAttr(f"{road2}.translateY", 0.1)
        cmds.parent(road2, env_group)
        side_roads.append(road2)

    # 建筑布局
    for bx in range(-block_num//2, block_num//2):
        for bz in range(-block_num//2, block_num//2):
            # 路口不造建筑
            if abs(bx) < 1 and abs(bz) < 1: continue
            block_center_x = (bx + 0.5) * block_size
            block_center_z = (bz + 0.5) * block_size
            for i in range(buildings_per_block):
                # 随机建筑位置
                x = block_center_x + random.uniform(-(block_size-main_road_width)/2+building_width/2, (block_size-main_road_width)/2-building_width/2)
                z = block_center_z + random.uniform(-(block_size-main_road_width)/2+building_width/2, (block_size-main_road_width)/2-building_width/2)
                bld_h = random.uniform(building_min, building_max)
                bld = cmds.polyCube(
                    w=building_width + random.uniform(-6, 8),
                    h=bld_h,
                    d=building_width + random.uniform(-6, 8),
                    name=f"building_{bx}_{bz}_{i}"
                )[0]
                cmds.setAttr(f"{bld}.translate", x, bld_h/2, z)
                cmds.parent(bld, env_group)
                # 10%概率屋顶加“设备”
                if random.random() < 0.1:
                    deco = cmds.polyCylinder(r=3, h=3, sx=8, sy=1, sz=1, name=f"roof_{bx}_{bz}_{i}")[0]
                    cmds.setAttr(f"{deco}.translate", x, bld_h+1.5, z)
                    cmds.parent(deco, env_group)

    # 路灯分布（主路两侧、辅路口）
    for axis in ['x', 'z']:
        for i in range(-block_num//2, block_num//2 + 1):
            for side in [-1, 1]:
                count = block_num if axis=='x' else block_num+1
                for j in range(count):
                    if axis=='x':
                        x = -city_half + j * block_size
                        z = side * (main_road_width/2 + 4)
                    else:
                        z = -city_half + j * block_size
                        x = side * (main_road_width/2 + 4)
                    y = 6 + random.uniform(0, 1.5)
                    lamp = cmds.polyCylinder(r=0.7, h=y, name=f"lamp_{axis}_{i}_{side}_{j}")[0]
                    cmds.setAttr(f"{lamp}.translate", x, y/2, z)
                    cmds.parent(lamp, env_group)
                    # 灯光节点
                    light = cmds.directionalLight(intensity=0.15)
                    light_transform = cmds.listRelatives(light, parent=True)[0]
                    cmds.setAttr(f"{light_transform}.translate", x, y + 1, z)
                    cmds.parent(light_transform, env_group)

    # 绿化/隔离带
    for i in range(-block_num//2, block_num//2 + 1):
        # 主路绿化
        for offset in [-main_road_width/2-6, main_road_width/2+6]:
            # 沿x轴
            hedge = cmds.polyCube(w=block_num*block_size+2*block_size, h=2.5, d=3, name=f"hedge_x_{i}_{offset}")[0]
            cmds.setAttr(f"{hedge}.translate", 0, 1.25, offset)
            cmds.parent(hedge, env_group)
            # 沿z轴
            hedge2 = cmds.polyCube(w=3, h=2.5, d=block_num*block_size+2*block_size, name=f"hedge_z_{i}_{offset}")[0]
            cmds.setAttr(f"{hedge2}.translate", offset, 1.25, 0)
            cmds.parent(hedge2, env_group)

    # 路边摆件：垃圾桶、长椅、广告牌（主路沿线均匀分布）
    for i in range(-block_num*block_size//2, block_num*block_size//2 + 1, 60):
        for side in [-1, 1]:
            # 垃圾桶
            bin1 = cmds.polyCylinder(r=2, h=4, name=f"bin_{i}_{side}")[0]
            cmds.setAttr(f"{bin1}.translate", i, 2, side*(main_road_width/2+8))
            cmds.parent(bin1, env_group)
            # 长椅
            if i % 120 == 0:
                bench = cmds.polyCube(w=8, h=1.5, d=2.5, name=f"bench_{i}_{side}")[0]
                cmds.setAttr(f"{bench}.translate", i, 0.8, side*(main_road_width/2+11))
                cmds.parent(bench, env_group)
            # 广告牌
            if i % 180 == 0:
                board = cmds.polyCube(w=6, h=8, d=1, name=f"board_{i}_{side}")[0]
                cmds.setAttr(f"{board}.translate", i, 4, side*(main_road_width/2+15))
                cmds.parent(board, env_group)

    print(f"复杂城市街景生成完毕，中心坐标为十字路口(0,0)，全部归于组：{group_name}")

create_complex_city_env()
