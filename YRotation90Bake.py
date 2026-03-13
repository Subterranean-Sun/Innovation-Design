import maya.cmds as cmds
import maya.api.OpenMaya as om
import math

def apply_group_transform_to_children(group):
    # 获取group世界矩阵和逆矩阵
    group_matrix = cmds.xform(group, query=True, matrix=True, worldSpace=True)
    m_group = om.MMatrix(group_matrix)
    m_group_inv = m_group.inverse()

    # 获取所有子物体
    children = cmds.listRelatives(group, children=True, fullPath=True) or []
    for child in children:
        # 获取子物体当前世界矩阵
        child_matrix = cmds.xform(child, query=True, matrix=True, worldSpace=True)
        m_child = om.MMatrix(child_matrix)

        # 新的子物体世界矩阵 = group_matrix * child_matrix_local
        # 要让子物体保持视觉位置不变，实际要把group的变换“烘焙”进来
        m_new = m_group * m_child

        # 断开子物体和group的父子关系（暂时）
        cmds.parent(child, world=True)
        # 应用新的世界矩阵
        cmds.xform(child, worldSpace=True, matrix=list(m_new))

    # group变换归零
    cmds.xform(group, translation=(0, 0, 0), rotation=(0, 0, 0), scale=(1, 1, 1))

    # 重新parent回group
    for child in children:
        cmds.parent(child, group)

def rotate_group_around_world_z_axis_and_bake(degree=90):
    sel = cmds.ls(selection=True, long=True)
    if not sel:
        cmds.warning("请先选中一个 group 组")
        return
    group = sel[0]

    # 旋转角度（弧度）
    angle = math.radians(degree)

    # 获取group当前世界矩阵
    group_matrix = cmds.xform(group, query=True, matrix=True, worldSpace=True)
    m_group = om.MMatrix(group_matrix)

    # 世界原点Z轴旋转矩阵
    rot_euler = om.MEulerRotation(0, angle, 0)
    rot_matrix = om.MTransformationMatrix()
    rot_matrix.rotateBy(rot_euler, om.MSpace.kWorld)
    m_rot = rot_matrix.asMatrix()

    # 新group世界矩阵
    m_new_group = m_rot * m_group
    cmds.xform(group, worldSpace=True, matrix=list(m_new_group))

    # 现在，把group的新变换“烘焙”到子物体，并把group重置
    apply_group_transform_to_children(group)

rotate_group_around_world_z_axis_and_bake(90)
