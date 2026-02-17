#librerias estandar
import subprocess
import os
import time
import socket
import threading
import signal
import webbrowser # para abrir el navegador
import roslaunch #necesario para usar la API de ROS en lugar de subprocess
from typing import List, Union, Optional, Callable
from urllib.parse import urlparse # para trabajar con urls
import shlex
import re
import queue

#librerias propias
from settings import Settings
variables = Settings()

''' --------------------------------------------------------------------
        funciones para ROS
    ---------------------------------------------------------------------------'''
# Función para comprobar si rosmaster está activo
def check_roscore() ->bool:
    """ Comprueba si roscore (rosmaster) está en ejecución.
    Returns:
        True si roscore está activo, False en caso contrario."""
    try:
        # Verificar si el proceso rosmaster está corriendo usando pgrep
        subprocess.check_output(["pgrep", "-f", "rosmaster"],stderr=subprocess.DEVNULL)
        return True
    except subprocess.CalledProcessError:
        #print("error de no existe rosmaster")
        variables.roscore_activo = False
        return False

# Función para obtener la IP de ROS_MASTER_URI
def get_ip_rosmaster() -> Optional[str]:
    """ Obtiene la IP del ROS_MASTER_URI.
    Returns:
        IP como string (ej. '192.168.0.2') o None si no está disponible. """
    ros_master_uri = os.environ.get("ROS_MASTER_URI")
    if not ros_master_uri:
        variables.rosmaster_uri ="no está definido"
        return None

    try:
        parsed = urlparse(ros_master_uri)
        variables.rosmaster_uri = parsed.hostname
        return parsed.hostname
    except Exception:
        variables.rosmaster_uri = "ROS_MASTER_URI error"
        return None

# Función para iniciar o detener roscore
def arranca_roscore(timeout_s: float = 5.0) -> bool:
    """    Arranca el proceso roscore si no está activo.

    Args:
        timeout_s: tiempo máximo (segundos) para comprobar que roscore ha arrancado.
    Returns:
        True si roscore está activo tras la llamada, False en caso contrario."""

    # Comprobación rápida: ¿ya está activo?
    try:
        subprocess.check_output(["pgrep", "-f", "rosmaster"], stderr=subprocess.DEVNULL)
        variables.roscore_activo = True
        return True
    except subprocess.CalledProcessError:
        pass  # no está activo → seguimos

    try:
        # Arrancar roscore en background
        subprocess.Popen(
            ["roscore"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        # Esperar a que rosmaster aparezca
        t0 = time.time()
        while time.time() - t0 < timeout_s:
            try:
                subprocess.check_output(["pgrep", "-f", "rosmaster"], stderr=subprocess.DEVNULL)
                variables.roscore_activo = True
                return True
            except subprocess.CalledProcessError:
                time.sleep(0.1)

        variables.roscore_activo = False
        return False  # timeout
    except Exception as e:
        print("Error arrancando roscore:", e)
        return False

"""LANZAR Y DETENER ROSLAUNCH---------------------------------------------------------------------------------------"""

#LANZAR ROSLAUNCH -- PARENT
def lanzar_roslaunch_api(cli_args: Union[List[str], tuple], bloquear: bool = False) -> roslaunch.parent.ROSLaunchParent:
    """
    Lanza un nodo o launch file usando roslaunch a partir de cli_args.

    Args:
        cli_args: lista o tupla equivalente al comando ROS.
                  Ejemplo:
                  [
                    '/path/to/ur3_bringup.launch',
                    'robot_ip:=192.168.0.80'
                  ]
        bloquear: si True, hace spin() y bloquea el hilo actual.

    Returns:
        ROSLaunchParent activo (permite shutdown posterior).
        
    ejemplo:
    cli_args = ['/home/master/catkin_ws/src/Universal_Robots_ROS_Driver/ur_robot_driver/launch/ur3_bringup.launch',
    'robot_ip:=192.168.0.80']
    parent = lanzar_roslaunch(cli_args)
    """
    if not isinstance(cli_args, (list, tuple)) or len(cli_args) == 0:
        raise ValueError("cli_args debe ser una lista o tupla no vacía")

    uuid = roslaunch.rlutil.get_or_generate_uuid(None, False)
    roslaunch.configure_logging(uuid)

    launch_file = cli_args[0]
    launch_args = cli_args[1:]

    resolved_launch = roslaunch.rlutil.resolve_launch_arguments([launch_file])[0]

    roslaunch_file = [(resolved_launch, launch_args)]

    parent = roslaunch.parent.ROSLaunchParent(uuid, roslaunch_file)
    parent.start()

    if bloquear:
        try:
            parent.spin()
        finally:
            parent.shutdown()

    return parent

def parar_roslaunch_api(parent):
    if parent is not None:
        try:
            parent.shutdown()  # Esto detiene todos los nodos lanzados por este parent
            print("ROSLaunchParent detenido correctamente")
        except Exception as e:
            print("Error al detener ROSLaunchParent:", e)
    else:
        print("No hay ROSLaunchParent activo")

#LANZAR ROSLAUNCH - SUBPROCESS:
def ejecutar_roslaunch(cli_args: Union[str, List[str]]) -> subprocess.Popen:
    """   Ejecuta un comando roslaunch a partir del CLI.
    Args:
        cli_args: comando completo como string
                  (ej. "roslaunch ur_robot_driver ur3_bringup.launch robot_ip:=192.168.0.80")
                  o lista de tokens
                  (ej. ["roslaunch", "ur_robot_driver", "ur3_bringup.launch", "robot_ip:=192.168.0.80"])
    Returns:
        subprocess.Popen del proceso lanzado.
    Raises:
        ValueError si el comando es inválido.
    Ejemplos:
    proc = ejecutar_roslaunch("roslaunch ur_robot_driver ur3_bringup.launch robot_ip:=192.168.0.80")
    o bien:
    proc = ejecutar_roslaunch(["roslaunch","ur_robot_driver","ur5_bringup.launch","robot_ip:=192.168.0.90"])
    """
    if isinstance(cli_args, str):
        cmd = shlex.split(cli_args)
    elif isinstance(cli_args, list):
        # Caso típico: lista con un único string
        if len(cli_args) == 1 and isinstance(cli_args[0], str):
            #shlex modulo de python que analiza strings
            cmd = shlex.split(cli_args[0]) #toma un string con un comando y lo divide en una lista de argumentos
        else:
            cmd = cli_args
    else:
        raise ValueError("cli_args debe ser str o List[str]")

    if not cmd or cmd[0] != "roslaunch":
        raise ValueError("El comando debe comenzar por 'roslaunch'")

    process = subprocess.Popen(
        cmd,
        #stdout=subprocess.PIPE,
        #stderr=subprocess.PIPE,
        stdout=None,  # None → hereda stdout del terminal
        stderr=None,  # None → hereda stderr del terminal
        #stdout=subprocess.PIPE,
        #stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        universal_newlines=True,
    )

    return process

def parar_roslaunch_subprocess(process):
    """
    Para un proceso roslaunch lanzado con subprocess.
    Solo usa .poll() y terminate().
    """
    if process is None:
        print("No hay proceso para parar")
        return

    # Comprobar si sigue vivo
    if process.poll() is None:
        print(f"Parando roslaunch (PID={process.pid})...")
        process.terminate()  # solicita terminar
    else:
        print("El proceso ya había terminado")

"""------------------------------------------------------------------------------------------------------------------"""



"""LANZAR Y DETENER ROSRUN---------------------------------------------------------------------------------------"""

#NO CONTEMPLAMOS OPCION DE ROSRUN PARENT
#rosrun no es un gestor de nodos, solo localiza y ejecuta un binario ROS y se desentiende de él.
#No maneja grupos de nodos, dependencias ni shutdowns, por lo que no tiene sentido un “Parent”.
#En cambio, roslaunch sí orquesta múltiples nodos, parámetros y señales, y por eso dispone de ROSLaunchParent.

def ejecutar_rosrun(cli_args: Union[str, List[str]]) -> subprocess.Popen:
    """    Ejecuta un comando rosrun a partir del CLI.
    Args:
        cli_args: comando completo como string
                  (ej. "rosrun turtlesim turtlesim_node")
                  o lista de tokens
                  (ej. ["rosrun", "turtlesim", "turtlesim_node"])
    Returns:
        subprocess.Popen del proceso lanzado.
    Raises:
        ValueError si el comando es inválido. """

    if isinstance(cli_args, str):
        cmd = shlex.split(cli_args)
    elif isinstance(cli_args, list):
        # Caso típico: lista con un único string
        if len(cli_args) == 1 and isinstance(cli_args[0], str):
            cmd = shlex.split(cli_args[0])
        else:
            cmd = cli_args
    else:
        raise ValueError("cli_args debe ser str o List[str]")

    if not cmd or cmd[0] != "rosrun":
        raise ValueError("El comando debe comenzar por 'rosrun'")

    process = subprocess.Popen(
        cmd,
        #stdout=subprocess.PIPE,
        #stderr=subprocess.PIPE,
        stdout=None,
        stderr=None,
        text=True,
        bufsize=1,
        universal_newlines=True,
    )

    return process

def parar_rosrun(process: subprocess.Popen):
    """
    Para un proceso rosrun lanzado con subprocess.
    """
    if process is None:
        print("No hay proceso rosrun para parar")
        return

    if process.poll() is None:
        print(f"Parando rosrun (PID={process.pid})...")
        process.terminate()
    else:
        print("El proceso rosrun ya había terminado")

"""------------------------------------------------------------------------------------------------------------------"""
#PARA LANZAR CUALQUIER COMANDO POR TERMINAL
def ejecutar_comando_terminal(cli_args: Union[str, List[str]]) -> bool:
    """
    Ejecuta un comando genérico en la terminal y devuelve True si se ejecutó sin errores.

    Args:
        cli_args: comando como string o lista de tokens.
                  Ejemplo string: "source ~/catkin_ws/devel/setup.bash"
                  Ejemplo lista: ["ls", "-l", "/home"]

    Returns:
        True si el comando terminó correctamente (exit code 0), False en caso contrario.
    """
    # Convertir a lista de tokens si es string
    if isinstance(cli_args, str):
        cmd = shlex.split(cli_args)
    elif isinstance(cli_args, list):
        cmd = cli_args
    else:
        raise ValueError("cli_args debe ser str o List[str]")

    try:
        # Ejecutar el comando y esperar a que termine
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,  # no imprimimos salida
            stderr=subprocess.PIPE,
            text=True,
            shell=False
        )
        # Retorna True si exit code = 0
        return result.returncode == 0

    except Exception as e:
        print(f"Error al ejecutar comando: {e}")
        return False


"""LANZAR ROSTOPIC (MUCHOS TIPOS)------------------------------------------------------------------------------------"""

#PARA LANZAR LOS ROSTOPIC ECHO E IR ACTUALIZANDO LA INTERFAZ CON X FRECUENCIA SIN BLOQUEARLA
def lector_rostopic(proc, data_queue, stop_event):
    """
    Lee stdout de un rostopic echo sin bloquear la GUI
    """
    while not stop_event.is_set():
        line = proc.stdout.readline()
        if not line:
            break
        #if random.random() < 0.01:
         #   print("[THREAD] línea:", line.strip())

        data_queue.put(line.strip())

def lanzar_rostopic_stream(cli_cmd):
    """
    Lanza un rostopic echo infinito y devuelve todo lo necesario
    """
    proc = ejecutar_rostopic_cli(cli_cmd)

    data_queue = queue.Queue()
    stop_event = threading.Event()

    thread = threading.Thread(
        target=lector_rostopic,
        args=(proc, data_queue, stop_event),
        daemon=True
    )

    thread.start()

    return proc, data_queue, stop_event



#FUNCION GENERAL (para vprn va bien) (para joint_states tmb funciona)
#POSIBLE PROBLEMA DE ESTA FUNCION ES QUE ROSTOPIC ECHO PUBLICA DE FORMA INFINTA MIENTRAS QUE ROSTOPIC LIST DE FORMA FINITA
def ejecutar_rostopic_cli(cli_args: Union[str, List[str]]) -> subprocess.Popen:
    """
    Ejecuta cualquier comando rostopic desde CLI y devuelve el proceso.

    Args:
        cli_args: comando CLI completo, por ejemplo:
                  "rostopic echo /joint_states"
                  "rostopic list"
                  "rostopic list | grep vrpn"
                  o ["rostopic", "echo", "/joint_states"]

    Returns:
        subprocess.Popen del proceso

    Raises:
        ValueError si el comando no es válido
    """

    use_shell = False

    """
    El shell es el intérprete del sistema que entiende y ejecuta la sintaxis de la línea de comandos, como los pipes (|), redirecciones y expansiones de variables.
    Los pipes requieren un shell porque no son comandos ejecutables, sino una construcción que el shell usa para conectar la salida de un proceso con la entrada de o
    """

    if isinstance(cli_args, str):
        cmd_str = cli_args.strip()
        if not cmd_str.startswith("rostopic"):
            raise ValueError("El comando debe comenzar con 'rostopic'")
        # Si hay pipes, usamos shell
        use_shell = "|" in cmd_str
        cmd = cmd_str if use_shell else shlex.split(cmd_str)

    elif isinstance(cli_args, list):
        if len(cli_args) == 1 and isinstance(cli_args[0], str):
            cmd_str = cli_args[0].strip()
            if not cmd_str.startswith("rostopic"):
                raise ValueError("El comando debe comenzar con 'rostopic'")
            use_shell = "|" in cmd_str
            cmd = cmd_str if use_shell else shlex.split(cmd_str)
        else:
            if cli_args[0] != "rostopic":
                raise ValueError("El comando debe comenzar con 'rostopic'")
            cmd = cli_args

    else:
        raise ValueError("cli_args debe ser str o List[str]")

    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
        shell=use_shell,
        universal_newlines=True,
    )

    return process


#FUNCION DEL JEFE ESPECIFICA PARA ROSTOPIC ECHO
def leer_topic_cli(cli_args: Union[str, List[str]]) -> subprocess.Popen:
    """     Lanza un 'rostopic echo' a partir del CLI y devuelve el proceso.
    Args:
        cli_args: comando CLI completo, por ejemplo:
                  "rostopic echo /joint_states"
                  o ["rostopic", "echo", "/joint_states"]
    Returns:
        subprocess.Popen del proceso rostopic echo
    Raises:
        ValueError si el comando no es válido
    Ejemplo:
    proc = leer_topic_cli("rostopic echo /joint_states")
    # Leer algunas líneas
    for _ in range(5):
    line = proc.stdout.readline()
    if line:
        print(line.strip())
    """

    if isinstance(cli_args, str):
        cmd = shlex.split(cli_args)
    elif isinstance(cli_args, list):
        # Caso lista con un solo string
        if len(cli_args) == 1 and isinstance(cli_args[0], str):
            cmd = shlex.split(cli_args[0])
        else:
            cmd = cli_args
    else:
        raise ValueError("cli_args debe ser str o List[str]")

    if len(cmd) < 3 or cmd[0] != "rostopic" or cmd[1] != "echo":
        raise ValueError("El comando debe ser del tipo: rostopic echo <topic>")

    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
        universal_newlines=True,
    )

    return process


def rostopic_list(cli_args: Union[str, list] = "rostopic list | grep vrpn") -> list:
    """
    Lanza 'rostopic list' con posible filtrado usando shell (ej. '| grep vrpn')
    y devuelve los topics como lista de strings.

    Args:
        cli_args: comando CLI completo como string
                  ejemplo: "rostopic list | grep vrpn"
                  o lista de tokens (solo rostopic list sin pipe)

    Returns:
        lista de topics (strings) que coinciden con el grep

    Raises:
        ValueError si el comando no es válido
    """

    # Si es lista, convertir a string
    if isinstance(cli_args, list):
        if len(cli_args) == 1 and isinstance(cli_args[0], str):
            cli_args = cli_args[0]
        else:
            cli_args = " ".join(cli_args)
    elif not isinstance(cli_args, str):
        raise ValueError("cli_args debe ser str o List[str]")

    # Ejecutar el comando con shell=True para que funcione el pipe
    process = subprocess.Popen(
        cli_args,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        universal_newlines=True
    )

    # Leer todas las líneas
    topics = [line.strip() for line in process.stdout if line.strip()]
    print(topics) #lo devuelve vacio pero el comando es ese
    print("hola")
    return topics

def leerVRPNtopics() -> List[str]:
    """
    Ejecuta 'rostopic list | grep vrpn' y devuelve los topics VRPN como lista de strings.

    Returns:
        Lista de topics VRPN encontrados.

    Raises:
        RuntimeError si el comando falla.
    """
    try:
        out = subprocess.check_output(
            "rostopic list | grep vrpn",
            shell=True,   # necesario para el pipe
            text=True
        )
        # Separar líneas y limpiar
        topics = [t.strip() for t in out.splitlines() if t.strip()]
        return topics
    except subprocess.CalledProcessError:
        # No hay topics VRPN todavía, devuelve lista vacía
        return []

#NO LA ESTAS USANDO:
def ejecutar_rostopic(cli_args: Union[str, List[str]]) -> subprocess.Popen:
    """
    Ejecuta un comando rostopic a partir del CLI.

    Args:
        cli_args: comando completo como string
                  (ej. "rostopic echo /joint_states")
                  o lista de tokens
                  (ej. ["rostopic", "echo", "/joint_states"])

    Returns:
        subprocess.Popen del proceso lanzado.

    Raises:
        ValueError si el comando es inválido.
    """
    if isinstance(cli_args, str):
        cmd = shlex.split(cli_args)
    elif isinstance(cli_args, list):
        # Caso lista con un solo string
        if len(cli_args) == 1 and isinstance(cli_args[0], str):
            cmd = shlex.split(cli_args[0])
        else:
            cmd = cli_args
    else:
        raise ValueError("cli_args debe ser str o List[str]")

    if not cmd or cmd[0] != "rostopic":
        raise ValueError("El comando debe comenzar por 'rostopic'")

    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
        universal_newlines=True,
    )

    return process
"""------------------------------------------------------------------------------------------------------------------"""



''' --------------------------------------------------------------------
    funciones para UNIVERSAL ROBOT
---------------------------------------------------------------------------'''
#LANZAR MOVEJ:

def lanzar_movej(cli_args: Union[str, List[str]]) -> bool:
    """
    Ejecuta un rostopic pub -1 y devuelve True si se lanzó correctamente.
    """

    # Parseo del comando
    if isinstance(cli_args, str):
        cmd = shlex.split(cli_args)
    elif isinstance(cli_args, list):
        if len(cli_args) == 1 and isinstance(cli_args[0], str):
            cmd = shlex.split(cli_args[0])
        else:
            cmd = cli_args
    else:
        raise ValueError("cli_args debe ser str o List[str]")

    # Validación mínima
    if len(cmd) < 4 or cmd[0] != "rostopic" or cmd[1] != "pub":
        raise ValueError("El comando debe ser del tipo: rostopic pub ...")

    try:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        _, stderr = process.communicate()

        return process.returncode == 0 and stderr.strip() == ""

    except Exception:
        return False

'''
       
def parar_ur3e(process): #VER ESTO
   try:
       subprocess.run("pkill -f roslaunch", shell=True, check=False)
       print("Todos los roslaunch han sido detenidos")
   except Exception as e:
       print("Error al detener roslaunch:", e)
# Función para lanzar el robot URX


import subprocess, time, sys, select

def arranca_ur3e(timeout=10):
   """
   Arranca el UR3e de forma bloqueante.
   Devuelve:
       ack (bool)
       process (Popen o None)
   """

   #comando = ("roslaunch ur_robot_driver ur3e_bringup.launch robot_ip:=192.168.0.80 kinematics_config:=" + "/home/master/catkin_ws/src/Universal_Robots_ROS_Driver/ur_calibration/etc/ur3e_calibration.yaml")
   comando = [
       "roslaunch",
       "ur_robot_driver",
       "ur3e_bringup.launch",
       "robot_ip:=192.168.0.80",
       "kinematics_config:=/home/master/catkin_ws/src/Universal_Robots_ROS_Driver/ur_calibration/etc/ur3e_calibration.yaml"
   ]
   process = subprocess.Popen(
       comando,
       stdout=subprocess.PIPE,
       stderr=subprocess.PIPE,
       text=True,
       #shell=True, # necesario por $(rospack find ...)
       bufsize=1,
       universal_newlines=True
   )
   print("eatoy aqui")

   t0 = time.time()
   # Pequeña espera inicial para que roslaunch haga setup de logs
   time.sleep(0.5)
   while time.time() - t0 < timeout:
       # --- errores ---
       #line_err = process.stderr.readline()
       # Usamos select para no bloquear
       rlist, _, _ = select.select([process.stdout, process.stderr], [], [], 0.1)
       for stream in rlist:
           line = stream.readline()
           if line:
               print(line.strip(), flush=True)
               if "Failed to connect to robot" in line:
                   return False, process
               if "started roslaunch server" in line:
                   return True, process
ut ---
   return False, process # dejamos el proceso vivo, lo matamos con otra funcion


def arranca_ur3e(timeout=10):
   """
   Arranca el UR3e de forma bloqueante.
   Devuelve:
       ack (bool)
       process (Popen o None)
   """

   comando = ("roslaunch ur_robot_driver ur3e_bringup.launch robot_ip:=192.168.0.80 kinematics_config:=$(rospack find ur_calibration)/etc/ur3e_calibration.yaml")
   process = subprocess.Popen(
       comando,
       stdout=subprocess.PIPE,
       stderr=subprocess.PIPE,
       text=True,
       shell=True, # necesario por $(rospack find ...)
       bufsize=1,
       universal_newlines=True
   )

   # Leer salida en tiempo real hasta detectar algo importante
   while True:
       # --- errores primero ---
       line_err = process.stderr.readline()
       if line_err:
           print(line_err.strip())
           if "Failed to connect to robot" in line_err:
               # fallo → dejamos que otra función lo termine ESTO VER
               process.terminate()
               return False, process

       # --- salida normal ---
       line_out = process.stdout.readline()
       if line_out:
           print(line_out.strip())
           if "started roslaunch server" in line_out:
               # arrancado correctamente
               return True, process

       # si el proceso termina antes
       if process.poll() is not None:
           return False, process
'''


def lanzar_ur5e():
    """   Lanza unicamente el UR5e y devuelve el proceso.
        Returns:
             process
        Ejemplo:
        ur5e_proccess = mruLab.lanzar_ur3e()
    """
    print("llegamos a lanzar ur5e")
    # TODO: comprobar el CLI si es correcto.
    proc = ejecutar_roslaunch("roslaunch ur_robot_driver ur5e_bringup.launch robot_ip:=192.168.0.90 kinematics_config:=$(rospack find ur_calibration)/etc/ur5e_calibration.yaml")
    return proc


''' --------------------------------------------------------------------
    funciones para ONROBOT
---------------------------------------------------------------------------'''


def abrir_ventana_browser(url: str) -> bool:
    """Abre una URL en el navegador por defecto.
        Args:
        url: URL completa (por ejemplo, "http://192.168.0.10/" o "https://..." )
        Returns:
        True si se lanzó la apertura, False si la URL no es válida.
        ejemplos:
        abrir_ventana_browser("https://www.umh.es")
    """
    if not isinstance(url, str):
        return False

    url = url.strip()
    if not url:
        return False

    # Si no incluye esquema, asumimos http
    if "://" not in url:
        url = "http://" + url

    try:
        return webbrowser.open(url, new=2)  # new=2 => nueva pestaña si es posible
    except Exception as e:
        print("Error al abrir el navegador:", e)
        return False

def abrir_ip_en_browser(ip: str) -> bool:
    """ abre http://<ip>/
    ejemplo:
        abrir_ip_en_browser("192.168.0.10")     # genera http://<ip>/"""

    ip = (ip or "").strip()
    if not ip:
        return False
    return abrir_ventana_browser(f"http://{ip}/")

''' --------------------------------------------------------------------
    funciones para CAMARAS
---------------------------------------------------------------------------'''
# se encuentran en fichero cameras.py

