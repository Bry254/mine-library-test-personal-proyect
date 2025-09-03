import minecraft_launcher_lib
import subprocess
import json
import sys
import os 

script_dir = os.path.dirname(os.path.abspath(__file__))
args = sys.argv
profile = args[-2]
game_dir = args[-1]
os.chdir(game_dir)

# profile = "fabric-loader-0.16.10-1.21.1"
# game_dir = '/home/brayan/minecraft/1.21.1/'

with open(script_dir+'/data.json', 'r') as archivo:
    contenido = archivo.read()
    
data = json.loads(contenido)
with open(os.path.dirname(os.path.abspath(__file__))+'/data.json', 'r') as archivo:
            contenido = archivo.read()
minecraft_base = json.loads(contenido)["lib_path"]

java_path = data['java_file']
auth_data = {
    "username": data['username'],
    "uuid": data['uuid'],
    "java": java_path,
    "jvm_arguments": f"-Xmx{data['ram_max']}G -Xms{data['ram_min']}G"
}


print('Minecraft path: '+ minecraft_base)
print('Perfil: ' + profile)
print('Instancia: ' + game_dir)

command = minecraft_launcher_lib.command.get_minecraft_command(profile, minecraft_base, auth_data)


for i, v  in enumerate(command):
    if v == "--gameDir":
        command[i+1] = game_dir
subprocess.run(command)
