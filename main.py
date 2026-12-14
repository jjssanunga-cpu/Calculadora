from kivymd.app import MDApp
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDFlatButton, MDIconButton


class Principal(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.expresion = ""
        self.historial = []

        layout_principal = BoxLayout(
            orientation="vertical", padding=[20, 15, 20, 20], spacing=10
        )

        # --- BARRA SUPERIOR DISCRETA (HISTORIAL) ---
        barra_superior = BoxLayout(size_hint=(1, 0.06))
        lbl_app = MDLabel(
            text="Calculadora",
            font_style="Subtitle2",
            theme_text_color="Custom",
            text_color=(0.55, 0.55, 0.6, 1),
        )
        btn_limpiar_hist = MDIconButton(
            icon="history",
            theme_text_color="Custom",
            text_color=(0.55, 0.55, 0.6, 1),
            on_press=lambda x: self.limpiar_historial(),
        )
        barra_superior.add_widget(lbl_app)
        barra_superior.add_widget(btn_limpiar_hist)
        layout_principal.add_widget(barra_superior)

        # --- HISTORIAL LIMPIO SIN CAJAS ---
        scroll = ScrollView(size_hint=(1, 0.16))
        self.lbl_historial = MDLabel(
            text="",
            halign="right",
            valign="bottom",
            font_style="Body2",
            theme_text_color="Custom",
            text_color=(0.45, 0.45, 0.5, 1),
            size_hint_y=None,
        )
        self.lbl_historial.bind(
            texture_size=lambda inst, val: setattr(inst, "height", val[1])
        )
        scroll.add_widget(self.lbl_historial)
        layout_principal.add_widget(scroll)

        # --- VISOR PRINCIPAL AMPLIO ---
        visor = BoxLayout(orientation="vertical", size_hint=(1, 0.22), spacing=4)

        self.lbl_operacion = MDLabel(
            text="",
            halign="right",
            font_style="H6",
            theme_text_color="Custom",
            text_color=(0.6, 0.6, 0.65, 1),
        )
        self.lbl_pantalla = MDLabel(
            text="0",
            halign="right",
            font_style="H3",
            theme_text_color="Custom",
            text_color=(1, 1, 1, 1),
        )
        visor.add_widget(self.lbl_operacion)
        visor.add_widget(self.lbl_pantalla)
        layout_principal.add_widget(visor)

        # --- TECLADO MODERNO PLANO ---
        grid_botones = GridLayout(cols=4, spacing=12, size_hint=(1, 0.56))

        botones = [
            ("AC", "accion"), ("BORRAR", "icono"), ("%", "accion"),   ("/", "operador"),
            ("7", "num"),     ("8", "num"),        ("9", "num"),      ("x", "operador"),
            ("4", "num"),     ("5", "num"),        ("6", "num"),      ("-", "operador"),
            ("1", "num"),     ("2", "num"),        ("3", "num"),      ("+", "operador"),
            ("+/-", "num"),   ("0", "num"),        (".", "num"),      ("=", "igual"),
        ]

        for texto, tipo in botones:
            if tipo == "num":
                bg = (0.13, 0.13, 0.15, 1)
                fg = (0.95, 0.95, 0.97, 1)
            elif tipo in ("accion", "icono"):
                bg = (0.20, 0.20, 0.23, 1)
                fg = (0.85, 0.85, 0.90, 1)
            elif tipo == "operador":
                bg = (0.14, 0.22, 0.32, 1)
                fg = (0.35, 0.70, 1.0, 1)
            elif tipo == "igual":
                bg = (0.22, 0.55, 0.95, 1)
                fg = (1, 1, 1, 1)

            if tipo == "icono":
                btn = MDIconButton(
                    icon="backspace-outline",
                    icon_size="24sp",
                    size_hint=(1, 1),
                    md_bg_color=bg,
                    theme_icon_color="Custom",
                    icon_color=fg,
                    on_press=lambda inst, t=texto: self.presionar_boton(t),
                )
            else:
                btn = MDFlatButton(
                    text=texto,
                    font_size="22sp",
                    size_hint=(1, 1),
                    md_bg_color=bg,
                    theme_text_color="Custom",
                    text_color=fg,
                    on_press=lambda inst, t=texto: self.presionar_boton(t),
                )

            btn._radius = 22
            grid_botones.add_widget(btn)

        layout_principal.add_widget(grid_botones)
        self.add_widget(layout_principal)

    def presionar_boton(self, valor):
        operadores = ["+", "-", "x", "/", "%"]

        if valor == "AC":
            self.expresion = ""
            self.lbl_pantalla.text = "0"
            self.lbl_operacion.text = ""
            return

        if valor == "BORRAR":
            if self.lbl_pantalla.text.startswith("Error"):
                self.expresion = ""
                self.lbl_pantalla.text = "0"
            else:
                self.expresion = self.expresion[:-1]
                self.lbl_pantalla.text = self.expresion if self.expresion else "0"
            return

        if valor == "+/-":
            if self.expresion and self.expresion[0] == "-":
                self.expresion = self.expresion[1:]
            elif self.expresion and self.expresion != "0":
                self.expresion = "-" + self.expresion
            self.lbl_pantalla.text = self.expresion if self.expresion else "0"
            return

        if valor == "=":
            if not self.expresion or self.expresion[-1] in operadores:
                return
            self.calcular_resultado()
            return

        if valor in operadores:
            if not self.expresion:
                return
            if self.expresion[-1] in operadores:
                self.expresion = self.expresion[:-1] + valor
                self.lbl_pantalla.text = self.expresion
                return

        if valor == ".":
            partes = (
                self.expresion.replace("+", " ")
                .replace("-", " ")
                .replace("x", " ")
                .replace("/", " ")
                .replace("%", " ")
                .split()
            )
            if partes and "." in partes[-1]:
                return
            if not self.expresion or self.expresion[-1] in operadores:
                self.expresion += "0."
                self.lbl_pantalla.text = self.expresion
                return

        if self.lbl_pantalla.text.startswith("Error"):
            self.expresion = ""

        self.expresion += valor
        self.lbl_pantalla.text = self.expresion

    def calcular_resultado(self):
        try:
            exp_eval = self.expresion.replace("x", "*")
            exp_eval = (
                exp_eval.replace("%", "/100*")
                if "%" in exp_eval and not exp_eval.endswith("%")
                else exp_eval.replace("%", "/100")
            )
            resultado = eval(exp_eval)

            if isinstance(resultado, float):
                resultado = round(resultado, 6)
                if resultado.is_integer():
                    resultado = int(resultado)

            registro = f"{self.expresion} = {resultado}"
            self.historial.append(registro)
            self.lbl_historial.text = "\n".join(self.historial)

            self.lbl_operacion.text = self.expresion
            self.lbl_pantalla.text = str(resultado)
            self.expresion = str(resultado)

        except ZeroDivisionError:
            self.lbl_operacion.text = self.expresion
            self.lbl_pantalla.text = "Error"
            self.expresion = ""
        except Exception:
            self.lbl_pantalla.text = "Error"
            self.expresion = ""

    def limpiar_historial(self):
        self.historial.clear()
        self.lbl_historial.text = ""


class RegistroApp(MDApp):
    def build(self):
        SC = ScreenManager()
        SC.add_widget(Principal(name="principal"))
        self.theme_cls.theme_style = "Dark"
        return SC


RegistroApp().run()