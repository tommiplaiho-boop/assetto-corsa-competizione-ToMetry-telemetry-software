import sys
from PyQt6.QtWidgets import QApplication
from gui import ToMetryApp

def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False) 
    
    main_win = ToMetryApp()
    main_win.show()
    
    main_win.destroyed.connect(app.quit)
    sys.exit(app.exec())

if __name__ == '__main__':
    main()