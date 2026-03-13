import maya.cmds as cmds
from maya import OpenMayaUI
from PySide6 import QtWidgets, QtCore
from shiboken6 import wrapInstance

def get_maya_main_window():
    main_window_ptr = OpenMayaUI.MQtUtil.mainWindow()
    return wrapInstance(int(main_window_ptr), QtWidgets.QWidget)

class ScaleByGroupUI(QtWidgets.QDialog):
    def __init__(self, parent=get_maya_main_window()):
        super(ScaleByGroupUI, self).__init__(parent)
        self.setWindowTitle("整体缩放动画物体")
        self.setMinimumWidth(300)
        self.group_name = None

        layout = QtWidgets.QVBoxLayout(self)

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

        self.apply_btn = QtWidgets.QPushButton("应用到所有动画物体")
        layout.addWidget(self.apply_btn)

        self.scale_slider.valueChanged.connect(self.scale_value.setValue)
        self.scale_value.valueChanged.connect(self.scale_slider.setValue)
        self.scale_value.valueChanged.connect(self.apply_scale)

        self.apply_btn.clicked.connect(self.setup_group)

    def setup_group(self):
        # 找到所有有关键帧的物体
        anim_objs = []
        for obj in cmds.ls(transforms=True, long=True):
            anim_curves = cmds.listConnections(obj, type="animCurve")
            if anim_curves:
                anim_objs.append(obj)
        if not anim_objs:
            cmds.warning("场景中没有动画物体。")
            return
        # 创建组
        group_name = "AnimScaleGroup"
        if not cmds.objExists(group_name):
            self.group_name = cmds.group(empty=True, name=group_name)
        else:
            self.group_name = group_name
        # 把所有动画物体parent到该组下
        for obj in anim_objs:
            if cmds.listRelatives(obj, parent=True) != [self.group_name]:
                try:
                    cmds.parent(obj, self.group_name)
                except:
                    pass
        # 设置初始缩放
        self.apply_scale(self.scale_value.value())

    def apply_scale(self, value):
        if self.group_name and cmds.objExists(self.group_name):
            scale = value/100.0
            cmds.setAttr(f"{self.group_name}.scaleX", scale)
            cmds.setAttr(f"{self.group_name}.scaleY", scale)
            cmds.setAttr(f"{self.group_name}.scaleZ", scale)

def show_scale_anim_objects_ui():
    global scale_anim_ui
    try:
        scale_anim_ui.close()
        scale_anim_ui.deleteLater()
    except:
        pass
    scale_anim_ui = ScaleByGroupUI()
    scale_anim_ui.show()

show_scale_anim_objects_ui()
