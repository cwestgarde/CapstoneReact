
from kivymd.app import MDApp
from kivy.lang import Builder
from kivy_garden.mapview import MapView, MapMarker
from kivy.properties import ListProperty, BooleanProperty, NumericProperty
from kivy.clock import Clock
from kivy.uix.widget import Widget
from kivy.graphics import Color, Line
from kivymd.uix.button import MDFloatingActionButton
import json


class PolygonLines(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.points = []
        self.line = None
        with self.canvas:
            Color(1, 0, 0, 1)  # Red color for lines
            self.line = Line(points=[], width=2)

    def update_points(self, points):
        self.line.points = points


class GeofencingMap(MapView):
    polygon_points = ListProperty([])
    is_drawing = BooleanProperty(False)
    geofence_status = BooleanProperty(False)
    max_points = 3  # Set to 3 for triangles
    min_zoom = NumericProperty(1)
    max_zoom = NumericProperty(20)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.user_marker = MapMarker(lat=50.664440, lon=-120.342985, source='user_icon.png')
        self.add_marker(self.user_marker)
        self.polygon_markers = []
        self.polygon_lines = PolygonLines()
        self.add_widget(self.polygon_lines)
        self.bind(on_map_relocated=self.update_lines)
        Clock.schedule_interval(self.simulate_position_update, 2)

        # Add zoom buttons
        self.add_widget(MDFloatingActionButton(
            icon="magnify-plus",
            on_press=self.zoom_in
        ))
        self.add_widget(MDFloatingActionButton(
            icon="magnify-minus",
            on_press=self.zoom_out
        ))

    def toggle_drawing_mode(self):
        self.is_drawing = not self.is_drawing
        if self.is_drawing:
            self.ids.draw_button.text = "Stop Drawing"
            self.clear_polygon()
            self.ids.status_label.text = "Click map to draw (max 4 points)"
        else:
            self.ids.draw_button.text = "Start Drawing"
            self.ids.status_label.text = "Drawing stopped"

    def clear_polygon(self):
        self.polygon_points = []
        self.remove_polygon_markers()
        self.polygon_lines.update_points([])
        self.ids.status_label.text = "Polygon cleared"

    def on_touch_down(self, touch):
        if self.is_drawing and not self.ids.control_panel.collide_point(*touch.pos):
            if len(self.polygon_points) >= self.max_points:
                self.toggle_drawing_mode()
                return True

            latlon = self.get_latlon_at(touch.x, touch.y, self.zoom)
            self.add_polygon_marker(latlon)
            self.polygon_points.append((latlon.lat, latlon.lon))
            self.update_lines()

            if len(self.polygon_points) == self.max_points:
                self.toggle_drawing_mode()
            return True
        return super().on_touch_down(touch)

    def add_polygon_marker(self, latlon):
        marker = MapMarker(lat=latlon.lat, lon=latlon.lon, source='vertex_icon.png')
        marker.size = (24, 24)
        self.add_marker(marker)
        self.polygon_markers.append(marker)

    def remove_polygon_markers(self):
        for marker in self.polygon_markers:
            self.remove_marker(marker)
        self.polygon_markers.clear()

    def update_lines(self, *args):
        if len(self.polygon_points) < 2:
            self.polygon_lines.update_points([])
            return

        points = []
        for lat, lon in self.polygon_points:
            x, y = self.get_window_xy_from(lat, lon, self.zoom)
            points.extend([x, y])

        if len(self.polygon_points) >= 3:
            lat, lon = self.polygon_points[0]
            x, y = self.get_window_xy_from(lat, lon, self.zoom)
            points.extend([x, y])

        self.polygon_lines.update_points(points)

    def zoom_in(self, *args):
        self.zoom = min(self.zoom + 1, self.max_zoom)

    def zoom_out(self, *args):
        self.zoom = max(self.zoom - 1, self.min_zoom)

    def simulate_position_update(self, dt):
        current_lat = self.user_marker.lat
        current_lon = self.user_marker.lon
        self.update_user_position(current_lat, current_lon)

    def update_user_position(self, lat, lon):
        self.user_marker.lat = lat
        self.user_marker.lon = lon
        self.geofence_status = self.check_point_in_polygon(lat, lon)
        status = "INSIDE" if self.geofence_status else "OUTSIDE"
        self.ids.status_label.text = f"Status: {status} - Points: {len(self.polygon_points)}"

    def check_point_in_polygon(self, lat, lon):
        if len(self.polygon_points) < 3:
            return False

        x, y = lon, lat
        inside = False
        n = len(self.polygon_points)

        for i in range(n):
            j = (i + 1) % n
            xi, yi = self.polygon_points[i][1], self.polygon_points[i][0]
            xj, yj = self.polygon_points[j][1], self.polygon_points[j][0]

            if (x == xi and y == yi) or (x == xj and y == yj):
                return True

            intersect = ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi)
            if intersect:
                inside = not inside

        return inside


class MainApp(MDApp):
    def build(self):
        return GeofencingMap()


if __name__ == '__main__':
    MainApp().run()
