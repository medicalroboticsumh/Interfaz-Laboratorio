# settings.py
from tkinter import StringVar
from tkinter import IntVar

# A singleton ensures that only one instance of a configuration object exists.
# The singleton pattern ensures all modules share the same global state.

class Settings:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Settings, cls).__new__(cls)
            #parametros de configuracion
            cls._instance.ur3e_ip = "192.168.0.80"
            cls._instance.ur5e_ip = "192.168.0.90"
            cls._instance.onrobot1_ip = "192.168.0.103"
            cls._instance.ur3e_pose_home = "0.0, -1.5708, 0.0, -1.5708, 0.0, 0.0" #radianes
            cls._instance.ur3e_pose_1 = "3.1416, -1.5708, 1.5708, -1.5708, -1.5708, -0.5236"  #180  -90   90  -90  -90  -30
            cls._instance.ur5e_pose_home = "0.0, -1.5708, 0.0, -1.5708, 0.0, 0.0"  #  0 -90 0 -90 0 0 en radianes
            cls._instance.ur5e_pose_1 = "-0.3491, -1.5708, 1.5708, -1.5708, -1.5708, 0.0"  # -20 -90   90  -90  -90  0

            #variables de control
            cls._instance.roscore_activo = False
            cls._instance.rosmaster_uri = StringVar
            cls._instance.robot_ur3e_on = False #
            cls._instance.robot_ur5e_on = True

            cls._instance.ur3e_parent = None
            cls._instance.ur5e_parent = None
            cls._instance.dual_parent = None

            cls._instance.ur3e_joint_last_value = None
            cls._instance.ur3e_wrench_last_value = None
            cls._instance.ur5e_joint_last_value = None
            cls._instance.ur5e_wrench_last_value = None

        return cls._instance







'''def init():
    print("Iniciando las variables globales")
    #ros
    global roscore_activo
    roscore_activo = False
    global rosmaster_uri
    rosmaster_uri = "sin asignar"


    # Estados individuales de los robots (4 columnas)
    global robots_iniciados
    robots_iniciados = [False, False, False, False]
    # PIDs de los procesos lanzados
    global procesos_robots
    procesos_robots = [None, None, None, None]
    # IP real de cada robot
    global robot_ips
    robot_ips = [None, None, None, None]
    # botones home
    global botones_home
    botones_home = [None, None, None, None]'''



