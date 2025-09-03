import minecraft_launcher_lib
minecraft_base = minecraft_launcher_lib.utils.get_minecraft_directory()
java_path = '/home/brayan/apps/jdk-23.0.1+11/bin/java'

current_max = 0

def set_status(status: str):
    print(status)

def set_progress(progress: int):
    if current_max != 0:
        print(f"{progress}/{current_max} {int(progress*100/current_max)}%")

def set_max(new_max: int):
    global current_max
    current_max = new_max

# Crear un objeto CallbackDict
micallback = {
    "setStatus": set_status,
    "setProgress": set_progress,
    "setMax": set_max,
}

print(minecraft_launcher_lib.utils.get_installed_versions(minecraft_base))
minecraft_launcher_lib.fabric.install_fabric("1.21.5", minecraft_base, callback=micallback, java=java_path)