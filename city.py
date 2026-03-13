import maya.cmds as cmds
import random

def create_city_env(group_name="cityEnv", road_length=100, road_width=10, building_rows=2, buildings_per_row=8):
    # 先删除已存在的同名组
    if cmds.objExists(group_name):
        cmds.delete(group_name)
    env_group = cmds.group(empty=True, name=group_name)
    
    # 创建道路
    road = cmds.polyCube(w=road_length, h=0.2, d=road_width, name="road")[0]
    cmds.parent(road, env_group)
    cmds.setAttr(f"{road}.translateY", 0.1)
    
    # 创建建筑
    bld_height = 10
    margin = 3
    row_z = [-road_width/2-7, road_width/2+7]
    for r in range(building_rows):
        for i in range(buildings_per_row):
            bld = cmds.polyCube(w=4, h=bld_height+random.randint(-2,3), d=4, name=f"building_{r}_{i}")[0]
            x = -road_length/2 + margin + i*(road_length-margin*2)/buildings_per_row + random.randint(-1,1)
            z = row_z[r] + random.randint(-1,1)
            cmds.setAttr(f"{bld}.translate", x, bld_height/2, z)
            cmds.parent(bld, env_group)
    
    # 路灯
    for i in range(0, road_length+1, 15):
        for side in [-1, 1]:
            lamp = cmds.polyCylinder(r=0.2, h=6, name=f"lamp_{i}_{side}")[0]
            lx = -road_length/2 + i
            lz = side*(road_width/2 + 2)
            cmds.setAttr(f"{lamp}.translate", lx, 3, lz)
            cmds.parent(lamp, env_group)
            light = cmds.directionalLight(intensity=0.5)
            cmds.setAttr(f"{light}.translate", lx, 6, lz)
            cmds.parent(cmds.listRelatives(light, parent=True)[0], env_group)
    
    # 简单道路摆件
    for i in range(0, road_length+1, 25):
        bin = cmds.polyCylinder(r=0.6, h=1, name=f"bin_{i}")[0]
        x = -road_length/2 + i + cmds.rand(-0.5,0.5)
        z = cmds.rand(-road_width/2+1, road_width/2-1)
        cmds.setAttr(f"{bin}.translate", x, 0.5, z)
        cmds.parent(bin, env_group)
    
    print(f"城市街景生成完毕，全部归于组：{group_name}")

create_city_env()
