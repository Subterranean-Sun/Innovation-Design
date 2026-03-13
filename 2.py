import maya.cmds as cmds
from maya import OpenMayaUI
from PySide6 import QtWidgets, QtCore
from shiboken6 import wrapInstance

def get_maya_main_window():
    main_window_ptr = OpenMayaUI.MQtUtil.mainWindow()
    return wrapInstance(int(main_window_ptr), QtWidgets.QWidget)

class AnimScalerUI(QtWidgets.QDialog):
    def __init__(self, parent=get_maya_main_window()):
        super(AnimScalerUI, self).__init__(parent)
        self.setWindowTitle("动画物体与灯光整体缩放")
        self.setMinimumWidth(300)
        self.group_name = "AnimScaleGroup"
        self.collected_objs = []  # 记录所有需要打组的物体和灯光

        layout = QtWidgets.QVBoxLayout(self)

        self.info = QtWidgets.QLabel("点击[查找+打组]以整体缩放动画物体和灯光")
        layout.addWidget(self.info)

        self.find_button = QtWidgets.QPushButton("查找动画物体和灯光并打组")
        layout.addWidget(self.find_button)

        self.scale_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.scale_slider.setMinimum(10)
        self.scale_slider.setMaximum(300)
        self.scale_slider.setValue(100)
        layout.addWidget(QtWidgets.QLabel("缩放倍率(%)"))
        layout.addWidget(self.scale_slider)

        self.scale_value = QtWidgets.QSpinBox()
        self.scale_value.setRange(10, 300)
        self.scale_value.setValue(100)
        layout.addWidget(self.scale_value)

        self.clear_button = QtWidgets.QPushButton("解散缩放组(恢复)")
        layout.addWidget(self.clear_button)

        # 信号
        self.find_button.clicked.connect(self.create_anim_group)
        self.scale_slider.valueChanged.connect(self.scale_value.setValue)
        self.scale_value.valueChanged.connect(self.scale_slider.setValue)
        self.scale_value.valueChanged.connect(self.apply_scale)
        self.clear_button.clicked.connect(self.clear_group)

    def find_lights_under(self, obj):
        """递归查找obj下的所有灯光（及变换节点）"""
        found = []
        children = cmds.listRelatives(obj, allDescendents=True, fullPath=True) or []
        for child in children:
            if cmds.objectType(child) in ['light', 'aiAreaLight', 'aiSkyDomeLight']:
                transform = cmds.listRelatives(child, parent=True, fullPath=True)
                if transform:
                    found.append(transform[0])
        return list(set(found))

    def create_anim_group(self):
        # 查找所有有动画曲线的transform
        anim_objs = []
        for obj in cmds.ls(transforms=True, long=True):
            if cmds.listConnections(obj, type="animCurve"):
                anim_objs.append(obj)
        if not anim_objs:
            cmds.warning("未找到动画物体。")
            self.info.setText("未找到动画物体。")
            return

        # 查找这些物体下所有灯光
        lights = []
        for obj in anim_objs:
            lights += self.find_lights_under(obj)

        # 合并所有需打组的物体和灯光（去重）
        group_objs = list(set(anim_objs + lights))
        self.collected_objs = group_objs

        # 创建空组
        if cmds.objExists(self.group_name):
            cmds.delete(self.group_name)
        group = cmds.group(empty=True, name=self.group_name)
        cmds.xform(group, ws=True, t=(0,0,0), ro=(0,0,0), s=(1,1,1))

        # parent所有目标到该组（保持世界位置不变）
        for obj in group_objs:
            try:
                cmds.parent(obj, group, a=True)
            except:
                pass

        self.info.setText("已分组，滑动控制整体缩放（按原点）")
        self.apply_scale(self.scale_value.value())

    def apply_scale(self, value):
        if cmds.objExists(self.group_name):
            scale = value/100.0
            cmds.setAttr(self.group_name + ".scaleX", scale)
            cmds.setAttr(self.group_name + ".scaleY", scale)
            cmds.setAttr(self.group_name + ".scaleZ", scale)

    def clear_group(self):
        # 恢复所有物体和灯光到世界层级
        if cmds.objExists(self.group_name):
            if self.collected_objs:
                for obj in self.collected_objs:
                    if cmds.objExists(obj):
                        try:
                            cmds.parent(obj, world=True)
                        except:
                            pass
            cmds.delete(self.group_name)
            self.info.setText("已解除分组，所有内容已恢复到世界层级。")
        else:
            self.info.setText("没有临时分组可解除。")

def show_anim_scaler_ui():
    global anim_scaler_ui
    try:
        anim_scaler_ui.close()
        anim_scaler_ui.deleteLater()
    except:
        pass
    anim_scaler_ui = AnimScalerUI()
    anim_scaler_ui.show()

show_anim_scaler_ui()
