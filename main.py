from flet import (Page, app, Button, ThemeMode, Row,  Divider, Text, RouteChangeEvent, View, TextField, Dropdown, dropdown, Icons, ProgressBar)
import minecraft_launcher_lib
import subprocess
import json
import os

with open(os.path.dirname(os.path.abspath(__file__))+'/data.json', 'r') as archivo:
            contenido = archivo.read()
minecraft_base = json.loads(contenido)["lib_path"]

class inicio():
    def __init__(self):
        self.desktop_path = os.path.join(os.path.expanduser("~"), "Escritorio")
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        
        self.start = Button('Jugar', icon=Icons.PLAY_ARROW, on_click=self.play)
        self.start_nvidia = Button('Jugar (Nvidia)', icon=Icons.PLAY_ARROW_OUTLINED, on_click=self.nvidia_play)
        self.atajo = Button('Crear atajo', icon=Icons.APP_SHORTCUT, on_click=self.crear_atajo)
        self.atajo_n = Button('Crear atajo con nvidia', icon=Icons.GRAPHIC_EQ, on_click=self.crear_atajo_n)
        
        self.ajustes = Button('Ajustes', icon=Icons.SETTINGS)
        
    def crear_atajo(self, e):
        shortcut_path = os.path.join(self.desktop_path, self.perfil.value + ".desktop")
        shortcut_content = f"""
[Desktop Entry]
Version=1.0
Type=Application
Name={self.perfil.value}
Comment=Minecraft {self.perfil.value}
Exec={self.script_dir}/.venv/bin/python {self.script_dir}/run.py {self.perfil.value} '{self.instancia.value}'
Icon={self.script_dir}/icon.png
Terminal=true
"""
        with open(shortcut_path, "w") as shortcut_file:
            shortcut_file.write(shortcut_content)
        os.chmod(shortcut_path, 0o755)
        print(f"Atajo creado en: {shortcut_path}")
        
    def crear_atajo_n(self, e):
        shortcut_path = os.path.join(self.desktop_path, "Nvidia_" + self.perfil.value + ".desktop")
        shortcut_content = f"""
[Desktop Entry]
Version=1.0
Type=Application
Name={self.perfil.value}
Comment=Minecraft {self.perfil.value}
Exec=prime-run {self.script_dir}/.venv/bin/python {self.script_dir}/run.py {self.perfil.value} '{self.instancia.value}'
Icon={self.script_dir}/nicon.png
Terminal=true
"""
        with open(shortcut_path, "w") as shortcut_file:
            shortcut_file.write(shortcut_content)
        os.chmod(shortcut_path, 0o755)
        print(f"Atajo creado en: {shortcut_path}")

    def generate_command(self):
        profile = self.perfil.value
        game_dir = self.instancia.value
        with open(self.script_dir+'/data.json', 'r') as archivo:
            contenido = archivo.read()
        data = json.loads(contenido)

        java_path = data['java_file']
        auth_data = {
            "username": data['username'],
            "uuid": data['uuid'],
            "java": java_path,
            "jvm_arguments": f"-Xmx{data['ram_max']}G -Xms{data['ram_min']}G",
        }

        print('Minecraft path '+ minecraft_base)
        print('Perfil ' + profile) 
        print('Instancia ' + game_dir)
        os.chdir(game_dir)
        command = minecraft_launcher_lib.command.get_minecraft_command(profile, minecraft_base, auth_data)

        for i, v  in enumerate(command):
            if v == "--gameDir":
                command[i+1] = game_dir
        return command
    
    def play(self, e):
        subprocess.Popen(self.generate_command(), start_new_session=True)

    def nvidia_play(self, e):
        cmd = self.generate_command()
        cmd.insert(0, 'prime-run')
        subprocess.Popen(cmd, start_new_session=True)
    
    def create_view(self, pagina : Page, data):
        self.perfil = Dropdown(options=[], icon=Icons.LIST, label='Perfil')
        for i in minecraft_launcher_lib.utils.get_installed_versions(minecraft_base):
            self.perfil.options.append(dropdown.Option(i['id']))
        self.instancia = TextField(data['game_path'], label='Instancia', icon=Icons.FOLDER)
        self.instalar = Button('Instalar otra version', icon=Icons.DOWNLOAD, on_click= lambda _: pagina.go('/installer'))
        pagina.views.append(
            View(
                "/",
                [
                  Row([self.ajustes, Text("Bienvenido " + data['username'])]),
                  self.instancia,
                  self.perfil,
                  self.start,
                  self.start_nvidia,
                  self.atajo,
                  self.atajo_n,
                  self.instalar,
                ]
            )
        )
class installer():
    def __init__(self, data):
        self.data = data
        self.max = 0
        self.progress = ProgressBar(0)
        self.status = Text("[ESTADO]")
        self.fabric_version = Dropdown(label='Versiones', options=[])
        for i in minecraft_launcher_lib.fabric.get_all_minecraft_versions():
            self.fabric_version.options.append(dropdown.Option(i['version']))
        self.micallback = {
            "setStatus": self.set_status,
            "setProgress": self.set_progress,
            "setMax": self.set_max,
        }

    def set_status(self, status: str):
        print(status)
        self.status.value = '[ESTADO] ' + status
        self.pagina.update()

    def set_progress(self, progress: int):
        print(f'{progress}/{self.max}')
        if self.max != 0:
            self.progress.value = progress/self.max
            self.pagina.update()

    def set_max(self, new_max: int):
        self.max = new_max

    def install_fabric(self, e):
        print('instalando en ' + minecraft_base)
        minecraft_launcher_lib.fabric.install_fabric(
            self.fabric_version.value, 
            minecraft_base,
            callback=self.micallback, 
            java=self.data['java_file']
        )
        self.status.value = '[ESTADO] Terminado'
        self.progress.value = 0

    def create_view(self, pagina :Page):
        self.pagina = pagina
        pagina.views.append(
            View(
                '/installer',
                [
                    Button('Regresar', icon=Icons.ARROW_BACK, on_click=lambda _: pagina.go('/')),
                    self.status,
                    self.progress,
                    Divider(),
                    Text('Minecraft Fabric'),
                    self.fabric_version,
                    Button('Instalar', icon=Icons.DOWNLOAD, on_click=self.install_fabric)

                ]
            )
        )
class launcher():
    def __init__(self):
        
        with open(os.path.dirname(os.path.abspath(__file__))+'/data.json', 'r') as archivo:
            contenido = archivo.read()
        self.data = json.loads(contenido)
        
        self.inicio = inicio()
        self.installer = installer(self.data)
        app(self.start)
    
    def start(self,pagina: Page):
        pagina.title = "MineCraft Launcher"
        pagina.theme_mode = ThemeMode.DARK
        pagina.window.width = 500
        pagina.window.height = 500
        
        def route_change(evento : RouteChangeEvent):
            pagina.views.clear()
            self.inicio.create_view(pagina, self.data)
            if pagina.route == "/installer":
                self.installer.create_view(pagina)    
            pagina.update()
            
        pagina.on_route_change = route_change
        
        def view_pop(view):
            pagina.views.pop()
            top_view = pagina.views[-1]
            pagina.go(top_view.route)

        pagina.on_route_change = route_change
        pagina.on_view_pop = view_pop
        pagina.go(pagina.route)

launcher()


# Download Libraries
# Download modules
# Download Assets