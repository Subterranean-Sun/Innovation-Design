import maya.cmds as cmds
from maya import OpenMayaUI
from PySide6 import QtWidgets, QtCore
from shiboken6 import wrapInstance

def get_maya_main_window():
    main_window_ptr = OpenMayaUI.MQtUtil.mainWindow()
    return wrapInstance(int(main_window_ptr), QtWidgets.QWidget)

class SpiderControllerUI(QtWidgets.QDialog):
    def __init__(self, parent=get_maya_main_window()):
        super().__init__(parent)
        self.setWindowTitle("Spider动画组控制器")
        self.setMinimumWidth(320)
        self.group_name = "spider"
        self.frame_start = 0
        self.frame_end = 200
        self.last_scale = 1.0

        layout = QtWidgets.QVBoxLayout(self)
        # 缩放
        self.scale_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.scale_slider.setRange(10, 300)
        self.scale_slider.setValue(100)
        layout.addWidget(QtWidgets.QLabel("整体缩放(%)"))
        layout.addWidget(self.scale_slider)
        self.scale_value = QtWidgets.QSpinBox()
        self.scale_value.setRange(10, 300)
        self.scale_value.setValue(100)
        layout.addWidget(self.scale_value)

        # XZ平面移动
        layout.addWidget(QtWidgets.QLabel("整体平移 (XZ)"))
        xz_layout = QtWidgets.QHBoxLayout()
        self.move_x = QtWidgets.QDoubleSpinBox()
        self.move_x.setRange(-10000, 10000)
        xz_layout.addWidget(QtWidgets.QLabel("X:"))
        xz_layout.addWidget(self.move_x)
        self.move_z = QtWidgets.QDoubleSpinBox()
        self.move_z.setRange(-10000, 10000)
        xz_layout.addWidget(QtWidgets.QLabel("Z:"))
        xz_layout.addWidget(self.move_z)
        layout.addLayout(xz_layout)

        # 步长
        self.step_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.step_slider.setRange(1, 100)
        self.step_slider.setValue(10)
        layout.addWidget(QtWidgets.QLabel("键盘移动步长"))
        layout.addWidget(self.step_slider)
        self.step_value = QtWidgets.QSpinBox()
        self.step_value.setRange(1, 100)
        self.step_value.setValue(10)
        layout.addWidget(self.step_value)

        # 其他按钮
        self.loop_btn = QtWidgets.QPushButton("设置循环动画 (帧0-200后自动重复)")
        layout.addWidget(self.loop_btn)

        # 信号连接
        self.scale_slider.valueChanged.connect(self.scale_value.setValue)
        self.scale_value.valueChanged.connect(self.scale_slider.setValue)
        self.scale_value.valueChanged.connect(self.apply_scale_and_step)
        self.move_x.valueChanged.connect(self.apply_translate)
        self.move_z.valueChanged.connect(self.apply_translate)
        self.step_slider.valueChanged.connect(self.step_value.setValue)
        self.step_value.valueChanged.connect(self.step_slider.setValue)
        self.loop_btn.clicked.connect(self.set_loop_animation)

        self.init_values()
        self.setFocusPolicy(QtCore.Qt.StrongFocus)

    def get_spider_children(self):
        # 只取spider组下的transform（含有mesh/joint/light/有动画的等）
        if not cmds.objExists(self.group_name):
            cmds.warning("未找到spider组")
            return []
        children = cmds.listRelatives(self.group_name, c=True, ad=True, f=True) or []
        result = []
        for obj in children:
            # 有动画曲线，或者是light/mesh
            anim_curves = cmds.listConnections(obj, type="animCurve")
            is_light = cmds.objectType(obj, isType='light') or 'Light' in cmds.nodeType(obj)
            is_mesh = cmds.listRelatives(obj, shapes=True, type='mesh') is not None
            is_joint = cmds.nodeType(obj) == "joint"
            if anim_curves or is_light or is_mesh or is_joint:
                result.append(obj)
        return list(set(result))  # 去重

    def init_values(self):
        # 读取spider组当前值
        if cmds.objExists(self.group_name):
            sx = cmds.getAttr(f"{self.group_name}.scaleX")
            self.scale_value.setValue(int(sx * 100))
            tx = cmds.getAttr(f"{self.group_name}.translateX")
            tz = cmds.getAttr(f"{self.group_name}.translateZ")
            self.move_x.setValue(tx)
            self.move_z.setValue(tz)
            self.last_scale = sx

    def apply_scale_and_step(self, value):
        # 缩放并同步调整步长
        scale = value / 100.0
        ratio = scale / (self.last_scale if self.last_scale != 0 else 1.0)
        if cmds.objExists(self.group_name):
            cmds.setAttr(f"{self.group_name}.scaleX", scale)
            cmds.setAttr(f"{self.group_name}.scaleY", scale)
            cmds.setAttr(f"{self.group_name}.scaleZ", scale)
        # 步长同步缩放
        new_step = int(self.step_value.value() * ratio)
        self.step_value.blockSignals(True)
        self.step_slider.blockSignals(True)
        self.step_value.setValue(max(1, min(new_step, 100)))
        self.step_slider.setValue(self.step_value.value())
        self.step_value.blockSignals(False)
        self.step_slider.blockSignals(False)
        self.last_scale = scale

    def apply_translate(self, *args):
        if cmds.objExists(self.group_name):
            cmds.setAttr(f"{self.group_name}.translateX", self.move_x.value())
            cmds.setAttr(f"{self.group_name}.translateZ", self.move_z.value())

    def set_loop_animation(self):
        # 只对spider组及其直接子物体所有动画属性设置循环
        attrs = ["translateX", "translateY", "translateZ", "rotateX", "rotateY", "rotateZ", "scaleX", "scaleY", "scaleZ"]
        applied = False
        for obj in [self.group_name] + self.get_spider_children():
            for attr in attrs:
                full_attr = f"{obj}.{attr}"
                if not cmds.objExists(full_attr): continue
                animCurves = cmds.listConnections(full_attr, type="animCurve")
                if not animCurves: continue
                for curve in animCurves:
                    cmds.setAttr(curve + ".preInfinity", 3)
                    cmds.setAttr(curve + ".postInfinity", 3)
                    applied = True
        msg = "已设置spider组及内部物体动画循环！" if applied else "未发现动画曲线！"
        QtWidgets.QMessageBox.information(self, "设置循环", msg)

    def keyPressEvent(self, event):
        step = self.step_value.value()
        tx = self.move_x.value()
        tz = self.move_z.value()
        if event.key() == QtCore.Qt.Key_W:
            tz += step
        elif event.key() == QtCore.Qt.Key_S:
            tz -= step
        elif event.key() == QtCore.Qt.Key_A:
            tx -= step
        elif event.key() == QtCore.Qt.Key_D:
            tx += step
        else:
            return
        self.move_x.setValue(tx)
        self.move_z.setValue(tz)
        self.apply_translate()

    def wheelEvent(self, event):
        delta = event.angleDelta().y() / 120
        new_scale = self.scale_value.value() + delta * 5
        new_scale = max(10, min(new_scale, 300))
        self.scale_value.setValue(new_scale)
        self.apply_scale_and_step(new_scale)

def show_spider_controller_ui():
    global spider_ui
    try:
        spider_ui.close()
        spider_ui.deleteLater()
    except:
        pass
    spider_ui = SpiderControllerUI()
    spider_ui.show()

show_spider_controller_ui()
