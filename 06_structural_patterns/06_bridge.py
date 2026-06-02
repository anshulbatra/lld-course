"""
Bridge Pattern
Separates an abstraction from its implementation so both can vary independently.

Problem it solves: If Shape × Color were done with inheritance, you'd need
  Circle_Red, Circle_Blue, Square_Red, Square_Blue... (m × n classes)
With Bridge: m + n classes, connected by composition.
"""

from abc import ABC, abstractmethod


# ─── Implementor (the "implementation" side) ──────────────────────────────────

class Renderer(ABC):
    """How to draw — implementation side."""

    @abstractmethod
    def render_circle(self, x: float, y: float, radius: float) -> None: ...

    @abstractmethod
    def render_rectangle(self, x: float, y: float, w: float, h: float) -> None: ...


class VectorRenderer(Renderer):
    def render_circle(self, x: float, y: float, radius: float) -> None:
        print(f"[Vector] Drawing circle at ({x},{y}) r={radius}")

    def render_rectangle(self, x: float, y: float, w: float, h: float) -> None:
        print(f"[Vector] Drawing rectangle at ({x},{y}) {w}x{h}")


class RasterRenderer(Renderer):
    def render_circle(self, x: float, y: float, radius: float) -> None:
        print(f"[Raster] Plotting pixels for circle at ({x},{y}) r={radius}")

    def render_rectangle(self, x: float, y: float, w: float, h: float) -> None:
        print(f"[Raster] Plotting pixels for rect at ({x},{y}) {w}x{h}")


class SVGRenderer(Renderer):
    def render_circle(self, x: float, y: float, radius: float) -> None:
        print(f'<circle cx="{x}" cy="{y}" r="{radius}"/>')

    def render_rectangle(self, x: float, y: float, w: float, h: float) -> None:
        print(f'<rect x="{x}" y="{y}" width="{w}" height="{h}"/>')


# ─── Abstraction (the "shape" side) ──────────────────────────────────────────

class Shape(ABC):
    """Abstraction — delegates rendering to the Renderer (bridge)."""

    def __init__(self, renderer: Renderer):
        self._renderer = renderer  # the BRIDGE

    @abstractmethod
    def draw(self) -> None: ...

    @abstractmethod
    def resize(self, factor: float) -> None: ...


class Circle(Shape):
    def __init__(self, x: float, y: float, radius: float, renderer: Renderer):
        super().__init__(renderer)
        self.x = x
        self.y = y
        self.radius = radius

    def draw(self) -> None:
        self._renderer.render_circle(self.x, self.y, self.radius)

    def resize(self, factor: float) -> None:
        self.radius *= factor


class Rectangle(Shape):
    def __init__(self, x: float, y: float, w: float, h: float, renderer: Renderer):
        super().__init__(renderer)
        self.x = x
        self.y = y
        self.w = w
        self.h = h

    def draw(self) -> None:
        self._renderer.render_rectangle(self.x, self.y, self.w, self.h)

    def resize(self, factor: float) -> None:
        self.w *= factor
        self.h *= factor


# ─── Real-world: Device × RemoteControl ──────────────────────────────────────

class Device(ABC):
    """Implementation side."""

    @abstractmethod
    def is_enabled(self) -> bool: ...
    @abstractmethod
    def enable(self) -> None: ...
    @abstractmethod
    def disable(self) -> None: ...
    @abstractmethod
    def get_volume(self) -> int: ...
    @abstractmethod
    def set_volume(self, percent: int) -> None: ...
    @abstractmethod
    def get_channel(self) -> int: ...
    @abstractmethod
    def set_channel(self, channel: int) -> None: ...


class TV(Device):
    def __init__(self):
        self._on = False
        self._volume = 30
        self._channel = 1

    def is_enabled(self) -> bool:
        return self._on

    def enable(self) -> None:
        self._on = True
        print("[TV] Powered ON")

    def disable(self) -> None:
        self._on = False
        print("[TV] Powered OFF")

    def get_volume(self) -> int:
        return self._volume

    def set_volume(self, percent: int) -> None:
        self._volume = max(0, min(100, percent))
        print(f"[TV] Volume: {self._volume}%")

    def get_channel(self) -> int:
        return self._channel

    def set_channel(self, channel: int) -> None:
        self._channel = channel
        print(f"[TV] Channel: {self._channel}")


class Radio(Device):
    def __init__(self):
        self._on = False
        self._volume = 50
        self._channel = 100

    def is_enabled(self) -> bool:
        return self._on

    def enable(self) -> None:
        self._on = True
        print("[Radio] Powered ON")

    def disable(self) -> None:
        self._on = False
        print("[Radio] Powered OFF")

    def get_volume(self) -> int:
        return self._volume

    def set_volume(self, percent: int) -> None:
        self._volume = max(0, min(100, percent))
        print(f"[Radio] Volume: {self._volume}%")

    def get_channel(self) -> int:
        return self._channel

    def set_channel(self, channel: int) -> None:
        self._channel = channel
        print(f"[Radio] Frequency: {self._channel} FM")


class RemoteControl(ABC):
    """Abstraction side."""

    def __init__(self, device: Device):
        self._device = device

    def toggle_power(self) -> None:
        if self._device.is_enabled():
            self._device.disable()
        else:
            self._device.enable()

    def volume_up(self) -> None:
        self._device.set_volume(self._device.get_volume() + 10)

    def volume_down(self) -> None:
        self._device.set_volume(self._device.get_volume() - 10)

    def channel_up(self) -> None:
        self._device.set_channel(self._device.get_channel() + 1)

    def channel_down(self) -> None:
        self._device.set_channel(self._device.get_channel() - 1)


class AdvancedRemoteControl(RemoteControl):
    """Refined abstraction — adds mute functionality."""

    def mute(self) -> None:
        self._device.set_volume(0)
        print("[Remote] Muted")

    def set_channel(self, channel: int) -> None:
        self._device.set_channel(channel)


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Bridge: Shape × Renderer ===")
    shapes = [
        Circle(5, 5, 10, VectorRenderer()),
        Circle(3, 3, 7, RasterRenderer()),
        Rectangle(0, 0, 20, 10, SVGRenderer()),
    ]
    for shape in shapes:
        shape.draw()

    print("\nSwapping renderer at runtime:")
    c = Circle(5, 5, 10, VectorRenderer())
    c.draw()
    c._renderer = SVGRenderer()   # bridge swap!
    c.draw()

    print("\n=== Bridge: RemoteControl × Device ===")
    tv = TV()
    remote = AdvancedRemoteControl(tv)
    remote.toggle_power()
    remote.volume_up()
    remote.volume_up()
    remote.channel_up()
    remote.mute()
    remote.toggle_power()

    print()
    radio = Radio()
    advanced = AdvancedRemoteControl(radio)
    advanced.toggle_power()
    advanced.set_channel(104)
    advanced.volume_up()
