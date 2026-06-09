import sys
import os
from PyQt6.QtWidgets import QApplication, QCheckBox
from PyQt6.QtCore import Qt, QRect

# Set paths
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from ui import PasswordGeneratorApp

def audit_widgets():
    app = QApplication(sys.argv)
    window = PasswordGeneratorApp()
    
    # Navigate to Generator page (index 1) so it becomes active and visible
    window.content_stack.setCurrentIndex(1)
    window.show()
    QApplication.processEvents()

    print("=== START ACTIVE TAB AUDIT ===")

    checkboxes = window.findChildren(QCheckBox)
    print(f"Found {len(checkboxes)} checkboxes in active Generator tab.")

    # Helper to get global geometry
    def get_global_geometry(widget):
        top_left = widget.mapToGlobal(widget.rect().topLeft())
        return QRect(top_left, widget.size())

    # Collect geometries of all visible widgets to check for overlaps
    all_widgets = []
    def collect_widgets(w):
        if w.isVisible() and w != window.centralWidget():
            all_widgets.append((w, get_global_geometry(w)))
        for child in w.children():
            if child.isWidgetType():
                collect_widgets(child)

    collect_widgets(window)

    for cb in checkboxes:
        cb_geom = get_global_geometry(cb)
        print(f"\nAuditing checkbox: '{cb.text()}'")
        print(f"  Local geometry: {cb.geometry()}")
        print(f"  Global geometry: {cb_geom}")
        print(f"  IsVisible: {cb.isVisible()}")
        print(f"  IsEnabled: {cb.isEnabled()}")
        
        # Check overlapping widgets that are higher in Z-order
        overlappers = []
        for other_w, other_geom in all_widgets:
            if other_w == cb or cb.isAncestorOf(other_w) or other_w.isAncestorOf(cb):
                continue
            if cb_geom.intersects(other_geom):
                overlappers.append(other_w)

        if overlappers:
            print(f"  [WARNING] Checkbox is intersected by the following widgets:")
            for o in overlappers:
                print(f"    - {o.__class__.__name__} | ObjectName: '{o.objectName()}' | Geometry: {get_global_geometry(o)}")
        else:
            print("  No overlapping widgets detected.")

    app.quit()

if __name__ == "__main__":
    audit_widgets()
