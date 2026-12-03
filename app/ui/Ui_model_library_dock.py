# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'model_library_dock.ui'
##
## Created by: Qt User Interface Compiler version 6.12.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QDockWidget, QSizePolicy, QVBoxLayout,
    QWidget)

class Ui_ModelLibraryDock(object):
    def setupUi(self, baseLibraryDock):
        if not baseLibraryDock.objectName():
            baseLibraryDock.setObjectName(u"baseLibraryDock")
        baseLibraryDock.setMinimumSize(QSize(300, 0))
        self.dockContents = QWidget()
        self.dockContents.setObjectName(u"dockContents")
        self.contentLayout = QVBoxLayout(self.dockContents)
        self.contentLayout.setObjectName(u"contentLayout")
        self.contentLayout.setContentsMargins(0, 0, 0, 0)
        baseLibraryDock.setWidget(self.dockContents)

        self.retranslateUi(baseLibraryDock)

        QMetaObject.connectSlotsByName(baseLibraryDock)
    # setupUi

    def retranslateUi(self, baseLibraryDock):
        pass
    # retranslateUi

