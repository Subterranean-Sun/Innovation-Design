import maya.cmds as cmds
import maya.api.OpenMaya as om
import math

def rotate_group_around_world_z_axis(degree=90):
    sel = cmds.ls(selection=True, long=True)
    if not sel:
        cmds.warning("请先选中一个 group 组")
        return
    group = sel[0]

    # 旋转角度（弧度）
    angle = math.radians(degree)

    # 获取group当前世界矩阵
    group_matrix = cmds.xform(group, query=True, matrix=True, worldSpace=True)
    m_matrix = om.MMatrix(group_matrix)
    
    # 构建绕世界Z轴旋转的变换矩阵（绕原点）
    rot_euler = om.MEulerRotation(0, angle,0) # XYZ顺序，Z轴旋转
    rot_matrix = om.MTransformationMatrix()
    rot_matrix.rotateBy(rot_euler, om.MSpace.kWorld)
    new_matrix = rot_matrix.asMatrix() * m_matrix

    # 提取新的平移和欧拉角
    trans = om.MTransformationMatrix(new_matrix)
    new_translation = trans.translation(om.MSpace.kWorld)
    new_rotation = trans.rotation() # 直接是MEulerRotation

    # 检查group是否有位移或旋转动画
    has_anim = any([
        cmds.listConnections(group+'.rotateX', type='animCurve'),
        cmds.listConnections(group+'.rotateY', type='animCurve'),
        cmds.listConnections(group+'.rotateZ', type='animCurve'),
        cmds.listConnections(group+'.translateX', type='animCurve'),
        cmds.listConnections(group+'.translateY', type='animCurve'),
        cmds.listConnections(group+'.translateZ', type='animCurve')
    ])

    if has_anim:
        # 动画帧范围
        start_time = cmds.findKeyframe(group, which='first')
        end_time = cmds.findKeyframe(group, which='last')
        for t in range(int(start_time), int(end_time)+1):
            cmds.currentTime(t)
            cur_matrix = cmds.xform(group, query=True, matrix=True, worldSpace=True)
            m_cur = om.MMatrix(cur_matrix)
            m_new = rot_matrix.asMatrix() * m_cur
            trans_new = om.MTransformationMatrix(m_new)
            pos = trans_new.translation(om.MSpace.kWorld)
            rot = trans_new.rotation()
            cmds.xform(group, worldSpace=True, matrix=m_new)
            cmds.setKeyframe(group, at="translateX", value=pos.x)
            cmds.setKeyframe(group, at="translateY", value=pos.y)
            cmds.setKeyframe(group, at="translateZ", value=pos.z)
            cmds.setKeyframe(group, at="rotateX", value=math.degrees(rot.x))
            cmds.setKeyframe(group, at="rotateY", value=math.degrees(rot.y))
            cmds.setKeyframe(group, at="rotateZ", value=math.degrees(rot.z))
    else:
        # 没动画直接设置
        cmds.xform(group, worldSpace=True, matrix=new_matrix)

rotate_group_around_world_z_axis(90)
