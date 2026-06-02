"""
Abstract Factory Pattern
Creates families of related objects without specifying concrete classes.

Key difference from Factory Method:
  Factory Method: one factory method, one product
  Abstract Factory: one factory interface, MULTIPLE related products
"""

from abc import ABC, abstractmethod


# ─── Example: UI Component Families (Dark / Light theme) ─────────────────────

class Button(ABC):
    @abstractmethod
    def render(self) -> str: ...

    @abstractmethod
    def on_click(self) -> str: ...


class TextInput(ABC):
    @abstractmethod
    def render(self) -> str: ...

    @abstractmethod
    def get_value(self) -> str: ...


class Checkbox(ABC):
    @abstractmethod
    def render(self) -> str: ...

    @abstractmethod
    def is_checked(self) -> bool: ...


# Light theme products
class LightButton(Button):
    def render(self) -> str:
        return "[ BUTTON (white bg, dark text) ]"

    def on_click(self) -> str:
        return "Light button clicked"


class LightTextInput(TextInput):
    def __init__(self, placeholder: str = ""):
        self._placeholder = placeholder
        self._value = ""

    def render(self) -> str:
        return f"[___{self._placeholder}___ (white bg)]"

    def get_value(self) -> str:
        return self._value


class LightCheckbox(Checkbox):
    def __init__(self, checked: bool = False):
        self._checked = checked

    def render(self) -> str:
        mark = "X" if self._checked else " "
        return f"[{mark}] (light)"

    def is_checked(self) -> bool:
        return self._checked


# Dark theme products
class DarkButton(Button):
    def render(self) -> str:
        return "[ BUTTON (dark bg, light text) ]"

    def on_click(self) -> str:
        return "Dark button clicked"


class DarkTextInput(TextInput):
    def __init__(self, placeholder: str = ""):
        self._placeholder = placeholder

    def render(self) -> str:
        return f"[___#dark/{self._placeholder}___]"

    def get_value(self) -> str:
        return ""


class DarkCheckbox(Checkbox):
    def __init__(self, checked: bool = False):
        self._checked = checked

    def render(self) -> str:
        mark = "✓" if self._checked else "○"
        return f"{mark} (dark)"

    def is_checked(self) -> bool:
        return self._checked


# Abstract Factory — creates the family
class UIComponentFactory(ABC):
    @abstractmethod
    def create_button(self) -> Button: ...

    @abstractmethod
    def create_text_input(self, placeholder: str = "") -> TextInput: ...

    @abstractmethod
    def create_checkbox(self, checked: bool = False) -> Checkbox: ...


class LightThemeFactory(UIComponentFactory):
    def create_button(self) -> Button:
        return LightButton()

    def create_text_input(self, placeholder: str = "") -> TextInput:
        return LightTextInput(placeholder)

    def create_checkbox(self, checked: bool = False) -> Checkbox:
        return LightCheckbox(checked)


class DarkThemeFactory(UIComponentFactory):
    def create_button(self) -> Button:
        return DarkButton()

    def create_text_input(self, placeholder: str = "") -> TextInput:
        return DarkTextInput(placeholder)

    def create_checkbox(self, checked: bool = False) -> Checkbox:
        return DarkCheckbox(checked)


# Application uses only the abstract factory — never knows concrete classes
class LoginForm:
    def __init__(self, factory: UIComponentFactory):
        self._email_input = factory.create_text_input("Enter email")
        self._password_input = factory.create_text_input("Enter password")
        self._remember_me = factory.create_checkbox()
        self._submit_btn = factory.create_button()

    def render(self) -> None:
        print("--- Login Form ---")
        print(f"  Email:    {self._email_input.render()}")
        print(f"  Password: {self._password_input.render()}")
        print(f"  Remember: {self._remember_me.render()}")
        print(f"  Submit:   {self._submit_btn.render()}")


# ─── Example 2: Cross-platform OS widgets ────────────────────────────────────

class Window(ABC):
    @abstractmethod
    def open(self, title: str) -> None: ...
    @abstractmethod
    def close(self) -> None: ...


class Dialog(ABC):
    @abstractmethod
    def show(self, message: str) -> None: ...
    @abstractmethod
    def get_result(self) -> str: ...


class WindowsWindow(Window):
    def open(self, title: str) -> None:
        print(f"[Windows] Opening window: {title}")
    def close(self) -> None:
        print("[Windows] Closing window")


class WindowsDialog(Dialog):
    def show(self, message: str) -> None:
        print(f"[Windows Dialog] {message}")
    def get_result(self) -> str:
        return "ok"


class MacWindow(Window):
    def open(self, title: str) -> None:
        print(f"[macOS] Opening window: {title}")
    def close(self) -> None:
        print("[macOS] Closing window")


class MacDialog(Dialog):
    def show(self, message: str) -> None:
        print(f"[macOS Sheet] {message}")
    def get_result(self) -> str:
        return "confirmed"


class OSFactory(ABC):
    @abstractmethod
    def create_window(self) -> Window: ...
    @abstractmethod
    def create_dialog(self) -> Dialog: ...


class WindowsFactory(OSFactory):
    def create_window(self) -> Window:
        return WindowsWindow()
    def create_dialog(self) -> Dialog:
        return WindowsDialog()


class MacFactory(OSFactory):
    def create_window(self) -> Window:
        return MacWindow()
    def create_dialog(self) -> Dialog:
        return MacDialog()


def get_os_factory(platform: str) -> OSFactory:
    factories = {"windows": WindowsFactory, "mac": MacFactory}
    if platform not in factories:
        raise ValueError(f"Unsupported platform: {platform}")
    return factories[platform]()


# Application code — never imports WindowsWindow or MacWindow directly
class Application:
    def __init__(self, factory: OSFactory):
        self._window = factory.create_window()
        self._dialog = factory.create_dialog()

    def run(self) -> None:
        self._window.open("My App")
        self._dialog.show("Welcome to My App!")
        result = self._dialog.get_result()
        print(f"User clicked: {result}")
        self._window.close()


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== UI Components: Light Theme ===")
    light_form = LoginForm(LightThemeFactory())
    light_form.render()

    print("\n=== UI Components: Dark Theme ===")
    dark_form = LoginForm(DarkThemeFactory())
    dark_form.render()

    print("\n=== Cross-platform: Windows ===")
    app = Application(get_os_factory("windows"))
    app.run()

    print("\n=== Cross-platform: macOS ===")
    app = Application(get_os_factory("mac"))
    app.run()
