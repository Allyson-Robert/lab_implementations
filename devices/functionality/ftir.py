from analysis.devices.functionality.functionality import FunctionalityBase

# TODO: Remove functionality, program should only plot, gui should be as static as possible
class FTIR(FunctionalityBase):
    def __init__(self, widget):
        super().__init__(widget)

    def setup_connections(self):
        self.widget.addKBtn.clicked.connect(self.on_add_button_clicked)
        self.widget.removeKBtn.clicked.connect(self.on_remove_button_clicked)
        # Debugging: Check if the buttons exist and are accessible
        print("addKBtn:", self.widget.addKBtn)
        print("removeKBtn:", self.widget.removeKBtn)
        print("Hit this")

    def on_add_button_clicked(self):
        print("Device button A clicked!")

    def on_remove_button_clicked(self):
        print("Device button B clicked")
