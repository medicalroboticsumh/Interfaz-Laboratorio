#librerias estandar
import subprocess
import threading
from tkinter import *
from tkinter import ttk, font
from tkinter import messagebox as mb
import PIL.Image #para importar imagenes. Es el paquete pillow
import PIL.ImageTk
import time
import cv2 #las openCV
#import tf
import numpy as np
import math
import os
#import tf.transformations as tf  # para convertir quaternion a RPY

# librerias propias
import mruLab
import cameras

from settings import Settings
variables = Settings()


class guiMain():

    # en la inicializacion se crean los layouts y widgets
    def __init__(self):
        self.ur3e_process = None
        self.raiz = Tk()
        self.raiz.title("Interfaz Sala Cirugía, ROS")

        self.raiz.resizable(width=True, height=True)
        self.raiz.geometry('1300x850')
        self.raiz.minsize(1100, 700)
        self.raiz.maxsize(1400, 1100)
        self.raiz.configure(bg='beige')
        fuente = font.Font(family="gothic", size=12, weight='bold')
        fuente1 = font.Font(family="gothic", size=16, weight='bold')

        # Labels
        #img1 = PIL.Image.open("./images/logo_umh2.png")
        #logoUmh = PIL.ImageTk.PhotoImage(img1)
        img2 = PIL.Image.open("./images/logo_mru.png")
        logoMru = PIL.ImageTk.PhotoImage(img2)
        img3 = PIL.Image.open("./images/image_ur3e.png")
        image_ur3e = PIL.ImageTk.PhotoImage(img3)
        img4 = PIL.Image.open("./images/image_ur5e.png")
        image_ur5e = PIL.ImageTk.PhotoImage(img4)
        img5= PIL.Image.open("./images/image_onrobot1.png")
        image_onrobot1 = PIL.ImageTk.PhotoImage(img5)
        img6 = PIL.Image.open("./images/image_ur5e_ur3e.png")
        image_ur5e_ur3e = PIL.ImageTk.PhotoImage(img6)

        '''LAYOUT'''
        '''-------------------------------
        # Status frame. hecho con grid
        --------------------------------'''
        status_frame = Frame(self.raiz, width=100, height=960, bg="lightblue", relief="solid", bd=1)
        status_frame.pack(side="left", anchor = "ne", fill = "both", padx=5, pady=5)
        Label(status_frame, text="System Status", bg="lightblue", font=fuente1).grid(row=0, column=0,columnspan=2, padx=5, pady=5)
        Label(status_frame, image=logoMru).grid(row=1, column=0,columnspan=2, padx=5, pady=5)
        separ1 = ttk.Separator(status_frame, orient='horizontal')
        separ1.grid(row=2, column=0,columnspan=2, padx=5, pady=5)
        self.botonIniciar = ttk.Button(status_frame, text="Iniciar Sistema", padding=(5, 5), command=self.iniciar)
        self.botonIniciar.grid(row=3, column=0,columnspan=2, padx=5, pady=5, sticky="ew")

        #ros_frame
        ros_frame = Frame(status_frame, width=100, height=200, bg="lightgrey", relief="solid", bd=2)
        ros_frame.grid(row=4, column=0,columnspan=2, padx=5, pady=5, sticky="ew")
        label_rosccore = Label(ros_frame, text="Roscore:", font=("Helvetica", 12))
        label_rosccore.grid(row=0, column=0 )
        self.label_info_roscore = Label(ros_frame, text="Roscore no iniciado", bg="white", font=("Helvetica", 14), width=20)
        self.label_info_roscore.grid(row=0, column=1 )
        label_rosmasteruri = Label(ros_frame, text="RosmasterUri:", font=("Helvetica", 12))
        label_rosmasteruri.grid(row=1, column=0, sticky="ew")
        self.label_info_rosmasteruri = Label(ros_frame, text="---------", bg="white", font=("Helvetica", 14), width=20)
        self.label_info_rosmasteruri.grid(row=1, column=1 )

        # connected_frame
        connected_frame = Frame(status_frame, width=100, height=200, bg="lightgrey", relief="solid", bd=2)
        connected_frame.grid(row=5, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        label_connected_frame = Label(connected_frame, text="Connected equipment ", font=fuente)
        label_connected_frame.grid(row=0, column=0)
        self.checkbutton_ur3e = Checkbutton(connected_frame,text = "Ur3e:", state='disabled')
        self.checkbutton_ur3e.grid(row=1, column=0, sticky="w")
        #self.label_connection_ur3e = Label(connected_frame, text=" -----", font=fuente)
        #self.label_connection_ur3e.grid(row=1, column=1, sticky="w")
        self.checkbutton_ur5e = Checkbutton(connected_frame, text="Ur5e", state='disabled')
        self.checkbutton_ur5e.grid(row=2, column=0,sticky="w")
        checkbutton_ur5cb = Checkbutton(connected_frame, text="Ur5cb", state='disabled')
        checkbutton_ur5cb.grid(row=3, column=0,sticky="w")
        self.checkbutton_optitrack = Checkbutton(connected_frame, text="Optitrack",state='disabled')
        self.checkbutton_optitrack.grid(row=4, column=0,sticky="w")
        self.checkbutton_forcesensor1 = Checkbutton(connected_frame, text="F/T 1",state='disabled')
        self.checkbutton_forcesensor1.grid(row=5, column=0,sticky="w")
        checkbutton_forcesensor2 = Checkbutton(connected_frame, text="F/T 2",state='disabled')
        checkbutton_forcesensor2.grid(row=6, column=0,sticky="w")
        checkbutton_forcesensor3 = Checkbutton(connected_frame, text="F/T 3",state='disabled')
        checkbutton_forcesensor3.grid(row=7, column=0,sticky="w")
        checkbutton_ultrasound = Checkbutton(connected_frame, text="Ultrasound",state='disabled')
        checkbutton_ultrasound.grid(row=8, column=0, sticky="w")
        checkbutton_laparoscope = Checkbutton(connected_frame, text="Laparoscopic camera",state='disabled')
        checkbutton_laparoscope.grid(row=9, column=0, sticky="w")
        checkbutton_camera1 = Checkbutton(connected_frame, text="Camera 1",state='disabled')
        checkbutton_camera1.grid(row=10, column=0, sticky="w")
        checkbutton_camera2 = Checkbutton(connected_frame, text="Camera 2",state='disabled')
        checkbutton_camera2.grid(row=11, column=0, sticky="w")
        checkbutton_phantomR = Checkbutton(connected_frame, text="PhantomOmni Right",state='disabled')
        checkbutton_phantomR.grid(row=12, column=0, sticky="w")
        checkbutton_phantomL = Checkbutton(connected_frame, text="PhantomOmni Left",state='disabled')
        checkbutton_phantomL.grid(row=13, column=0, sticky="w")

        # comunication_frame
        communication_frame = Frame(status_frame, width=100, height=200, bg="lightgrey", relief="solid", bd=2)
        communication_frame.grid(row=6, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        label_communication_frame = Label(communication_frame, text="Communications ", font=fuente)
        label_communication_frame.grid(row=0, column=0)

        #salir
        botonSalir = ttk.Button(status_frame, text="Salir", padding=(5, 5), command=self.salir)
        botonSalir.grid(row=7, column=0, columnspan=2, padx=5, pady=5, sticky="ew")

        '''-------------------------------
        # Configuration frame
        --------------------------------'''
        configuration_frame = Frame(self.raiz, width=1280, height=960, bg="grey", relief="solid", bd=1)
        configuration_frame.pack(side="right", expand = 1, anchor = "nw", fill = "both", padx=5, pady=5)
        Label(configuration_frame, text="System Configuration", bg="grey", font = fuente1).pack(padx=5, pady=5)

        # Configuration tabs
        notebook = ttk.Notebook(configuration_frame)
        notebook.pack(expand=True, fill="both")

        #robot tab
        robots_tab = Frame(notebook, bg="lightgrey")
        # Ur3e_frame
        ur3e_frame = Frame(robots_tab, width=1180, height=100, bg="lightgrey", relief="solid", bd=2)
        ur3e_frame.grid(row=0, column=0, padx=5, pady=5, sticky="wens")
        imagen_ur3e = ttk.Label(ur3e_frame, image=image_ur3e, width=2, anchor="center")
        imagen_ur3e.grid(row=0, column=0, rowspan=3)
        label_ur3e = Label(ur3e_frame, text="UR3e: ", font=fuente1, fg="blue")
        label_ur3e.grid(row=0, column=1)
        self.label_ur3e_ip = Label(ur3e_frame, text=f"configurado como: {variables.ur3e_ip}", width=40, font=fuente, fg="blue")
        self.label_ur3e_ip.grid(row=0, column=2, sticky="e")
        self.botonCalibrarUr3e = ttk.Button(ur3e_frame, text="✓ Calibrar", padding=(5, 5), command=self.calibrarRobotUr3e)
        self.botonCalibrarUr3e.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        #self.botonLanzarUr3e = ttk.Button(ur3e_frame, text="▶  UR3e", padding=(5, 5), command=self.lanzarRobotUr3e)
        self.botonLanzarUr3e = ttk.Button(ur3e_frame, text="▶  UR3e", padding=(5, 5), command=self.lanzarRobotUr3e_api)
        self.botonLanzarUr3e.grid(row=1, column=2, padx=5, pady=5, sticky="ew")
        self.botonHomeUr3e = ttk.Button(ur3e_frame, text="☗ Home", padding=(5, 5), command=self.homeRobotUr3e, state="disabled")
        self.botonHomeUr3e.grid(row=1, column=4, padx=5, pady=5, sticky="ew")
        self.botonPose1Ur3e = ttk.Button(ur3e_frame, text=" Pose 1", padding=(5, 5), command=self.pose1RobotUr3e, state="disabled")
        self.botonPose1Ur3e.grid(row=1, column=5, padx=5, pady=5, sticky="ew")
        self.label_ur3e_info = Label(ur3e_frame, text="info of the roslaunch process",width=110, font=("Helvetica", 12))
        self.label_ur3e_info.grid(row=2, column=1, columnspan=9, sticky="ew")

        separ2 = ttk.Separator(ur3e_frame, orient='horizontal')
        separ2.grid(row=3, column=0, columnspan=9, padx=5, pady=5)
        self.label_ur3e_jointstate = Label(ur3e_frame, text="Joint State ", font=("Helvetica", 14))
        self.label_ur3e_jointstate.grid(row=4, column=0)
        self.label_ur3e_jointstate_info = Label(ur3e_frame, text=" topic /joint_states", width=110, font=("Helvetica", 12))
        self.label_ur3e_jointstate_info.grid(row=4, column=1, columnspan=9, sticky="ew")
        separ3 = ttk.Separator(ur3e_frame, orient='horizontal')
        separ3.grid(row=5, column=0, columnspan=9, padx=5, pady=5)
        label_ur3e_wrench = Label(ur3e_frame, text="Wrench State (SRefBase) ", font=("Helvetica", 14))
        label_ur3e_wrench.grid(row=6, column=0)
        self.label_ur3e_wrench_info = Label(ur3e_frame, text=" topic /wrench", width=110, font=("Helvetica", 12))
        self.label_ur3e_wrench_info.grid(row=6, column=1, columnspan=9, sticky="ew")

        # Ur5e_frame
        ur5e_frame = Frame(robots_tab, width=1180, height=100, bg="lightgrey", relief="solid", bd=2)
        ur5e_frame.grid(row=1, column=0, padx=5, pady=5, sticky="wens")
        imagen_ur5e = ttk.Label(ur5e_frame, image=image_ur5e, width=2, anchor="center")
        imagen_ur5e.grid(row=0, column=0, rowspan=3)
        label_ur5e = Label(ur5e_frame, text="UR5e: ", font=fuente1, fg="blue")
        label_ur5e.grid(row=0, column=1)
        self.label_ur5e_ip = Label(ur5e_frame, text=f"configurado como: {variables.ur5e_ip}", width=40, font=fuente, fg="blue")
        self.label_ur5e_ip.grid(row=0, column=2, sticky="e")
        self.botonCalibrarUr5e = ttk.Button(ur5e_frame, text="✓ Calibrar", padding=(5, 5), command=self.calibrarRobotUr5e)
        self.botonCalibrarUr5e.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        self.botonLanzarUr5e = ttk.Button(ur5e_frame, text="▶  UR5e", padding=(5, 5), command=self.lanzarRobotUr5e_api)
        self.botonLanzarUr5e.grid(row=1, column=2, columnspan=2, padx=5, pady=5, sticky="ew")
        self.botonHomeUr5e = ttk.Button(ur5e_frame, text="☗ Home", padding=(5, 5), command=self.homeRobotUr5e, state="disabled")
        self.botonHomeUr5e.grid(row=1, column=4, padx=5, pady=5, sticky="ew")
        self.botonPose1Ur5e = ttk.Button(ur5e_frame, text=" Pose 1", padding=(5, 5), command=self.pose1RobotUr5e, state="disabled")
        self.botonPose1Ur5e.grid(row=1, column=5, padx=5, pady=5, sticky="ew")
        self.label_ur5e_info = Label(ur5e_frame, text=" info of the roslaunch process", width=110, font=("Helvetica", 12))
        self.label_ur5e_info.grid(row=2, column=1, columnspan=9, sticky="ew")
        separ4 = ttk.Separator(ur5e_frame, orient='horizontal')
        separ4.grid(row=3, column=0, columnspan=9, padx=5, pady=5)
        label_ur5e_jointstate = Label(ur5e_frame, text="Joint State ", font=("Helvetica", 14))
        label_ur5e_jointstate.grid(row=4, column=0)
        self.label_ur5e_jointstate_info = Label(ur5e_frame, text=" topic /joint_states", width=110, font=("Helvetica", 12))
        self.label_ur5e_jointstate_info.grid(row=4, column=1, columnspan=9, sticky="ew")
        separ5 = ttk.Separator(ur5e_frame, orient='horizontal')
        separ5.grid(row=5, column=0, columnspan=9, padx=5, pady=5)
        label_ur5e_wrench = Label(ur5e_frame, text="Wrench State (SRefBase) ", font=("Helvetica", 14))
        label_ur5e_wrench.grid(row=6, column=0)
        self.label_ur5e_wrench_info = Label(ur5e_frame, text=" topic /wrench", width=110, font=("Helvetica", 12))
        self.label_ur5e_wrench_info.grid(row=6, column=1, columnspan=9, sticky="ew")

        # Dual_frame
        dual_frame = Frame(robots_tab, width=1180, height=100, bg="lightgrey", relief="solid", bd=2)
        dual_frame.grid(row=2, column=0, padx=5, pady=5, sticky="wens")
        imagen_dual = ttk.Label(dual_frame, image=image_ur5e_ur3e, width=4, anchor="center")
        imagen_dual.grid(row=0, column=0, rowspan=3)
        label_dual = Label(dual_frame, text="Dual Configuration: ", font=fuente1, fg="blue")
        label_dual.grid(row=0, column=1)
        self.label_dual_ip = Label(dual_frame, text=" Ur3e & Ur5e", width=40, font=fuente, fg="blue")
        self.label_dual_ip.grid(row=0, column=2, sticky="e", padx=15,)
        self.botonLanzardual = ttk.Button(dual_frame, text="▶  UR5e and Ur3e", padding=(5, 5), command=self.lanzaDualRobots_api)
        self.botonLanzardual.grid(row=1, column=2, columnspan=2, padx=5, pady=5, sticky="ew")
        self.botonDualHomeUR5e = ttk.Button(dual_frame, text="☗ Home UR5e", padding=(5, 5), command=self.homeDualRobotUr5e,
                                        state="disabled")
        self.label_dual_info = Label(dual_frame, text=" info of the roslaunch process", width=110, font=("Helvetica", 12))
        self.label_dual_info.grid(row=2, column=1, columnspan=9, sticky="ew")
        self.botonDualHomeUR5e.grid(row=3, column=3, padx=5, pady=5, sticky="ew")
        self.botonDualHomeUR3e = ttk.Button(dual_frame, text="☗ Home UR3e", padding=(5, 5), command=self.homeDualRobotUr3e,
                                            state="disabled")
        self.botonDualHomeUR3e.grid(row=3, column=2, padx=5, pady=5, sticky="ew")
        self.botonDualPose1UR5e = ttk.Button(dual_frame, text="Pose 1 UR5e", padding=(5, 5), command=self.pose1DualRobotUr5e,
                                        state="disabled")
        self.botonDualPose1UR5e.grid(row=4, column=3, padx=5, pady=5, sticky="ew")
        self.botonDualPose1UR3e = ttk.Button(dual_frame, text="Pose 1 UR3e", padding=(5, 5), command=self.pose1DualRobotUr3e,
                                            state="disabled")
        self.botonDualPose1UR3e.grid(row=4, column=2, padx=5, pady=5, sticky="ew")

        # forcesensor tab
        forcesensor_tab = Frame(notebook, bg="lightgrey")
        # onrobot1_frame
        onrobot1_frame = Frame(forcesensor_tab, width=1180, height=100, bg="lightgrey", relief="solid", bd=2)
        onrobot1_frame.grid(row=0, column=0, padx=5, pady=5, sticky="wens")
        imagen_onrobot1 = ttk.Label(onrobot1_frame, image=image_onrobot1, width=2, anchor="center")
        imagen_onrobot1.grid(row=0, column=0, rowspan=2)
        label_onrobot1 = Label(onrobot1_frame, text="OnRobot: ", font=("Helvetica", 14))
        label_onrobot1.grid(row=0, column=1)
        self.botonBrowserOnrobot1 = ttk.Button(onrobot1_frame, text="ℹ︎ Zero OnRobot1", padding=(5, 5),
                                              command=self.browserOnRobot1)
        self.botonBrowserOnrobot1.grid(row=0, column=2, padx=5, pady=5, sticky="ew")
        self.botonLanzaronrobot1 = ttk.Button(onrobot1_frame, text="▶  OnRobot1 node", padding=(5, 5), command = self.lanzarOnRobot1)
        self.botonLanzaronrobot1.grid(row=0, column=3, padx=5, pady=5, sticky="ew")
        self.label_onrobot1_ip = Label(onrobot1_frame, text=" IP of the OnRobot ", width=40, font=("Helvetica", 12))
        self.label_onrobot1_ip.grid(row=0, column=4, sticky="e")

        self.botonPublicarFuerzasonrobot1 = ttk.Button(onrobot1_frame, text="▶  Publicar Fuerzas", padding=(5, 5), command = self.PublicarFuerzasOnRobot1)
        self.botonPublicarFuerzasonrobot1.grid(row=1, column=3, padx=5, pady=5, sticky="ew")
        self.label_onrobot1_info = Label(onrobot1_frame, text=" -----------------------------------------", width=110,font=("Helvetica", 12))
        self.label_onrobot1_info.grid(row=1, column=4, columnspan=9, sticky="ew") #LABEL QUE ME INDICA SI SE ESTAN PUBLICNDO O NO LAS FUERZAS

        # navigation tab
        navigation_tab = Frame(notebook, bg="lightgrey")

        # optitrack_frame
        optitrack_frame = Frame(navigation_tab, width=1180, height=100, bg="lightgrey", relief="solid", bd=2)
        optitrack_frame.grid(row=0, column=0, padx=5, pady=5, sticky="wens")
        #self.botonLanzaroptitrack = ttk.Button(optitrack_frame, text="▶  Optitrack", padding=(5, 5), command = self.lanzarVRPN)
        self.botonLanzaroptitrack = ttk.Button(optitrack_frame, text="▶  Optitrack", padding=(5, 5),command=self.lanzarVRPN_api)
        self.botonLanzaroptitrack.grid(row=0, column=3, padx=5, pady=5, sticky="ew")
        self.botonBodyRigidsoptitrack = ttk.Button(optitrack_frame, text="Body Rigids", padding=(5, 5), command = self.leerbodyrigids, state="disabled")
        self.botonBodyRigidsoptitrack.grid(row=1, column=3, padx=5, pady=5, sticky="ew")
        self.label_statusoptitrack = Label(optitrack_frame, text=" Status optitrack", width=40, font=("Helvetica", 12))
        self.label_statusoptitrack.grid(row=0, column=4, sticky="ew")
        self.label_statusoptitrack_info = Label(optitrack_frame, text=" ---------------------------------------------------", width=100,
                                     font=("Helvetica", 12))
        self.label_statusoptitrack_info.grid(row=1, column=4, sticky="e")

        # ultrasound tab
        ultrasound_tab = Frame(notebook, bg="lightgrey")

        # cameras tab
        cameras_tab = Frame(notebook, bg="lightgrey")
        viewer_webcam = cameras.WebcamViewer(cameras_tab, device_index=0, fps=30, width=320, height=240)
        viewer_webcam.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="wens")
        boton_start_webcam = ttk.Button(cameras_tab, text="▶  start webcam", padding=(5, 5), command=viewer_webcam.start)
        boton_start_webcam.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        boton_stop_webcam = ttk.Button(cameras_tab, text="◼︎ stop webcam", padding=(5, 5), command=viewer_webcam.stop)
        boton_stop_webcam.grid(row=1, column=1, padx=15, pady=5, sticky="ew")

        notebook.add(robots_tab, text="Robots")
        notebook.add(forcesensor_tab, text="Forcesensors")
        notebook.add(navigation_tab, text="Navigation")
        notebook.add(ultrasound_tab, text="Ultrasound")
        notebook.add(cameras_tab, text="Cameras")


        #comprobar el estado inicial por si se quedo activo el rosmaster
        ack = mruLab.check_roscore()
        print("antes de llamar a toogle_roscore mruLab.check_roscore ack: ", ack)
        if ack == True:
            self.botonIniciar.config(text="Parar sistema")
            self.label_info_roscore.config(text="SISTEMA YA INICIADO", width=20, fg="red")
            self.label_info_roscore.update() # actualiza el label
            self.label_info_rosmasteruri.config(text= str(variables.rosmaster_uri), width=20, fg="green")
            self.label_info_rosmasteruri.update()
        else:
            self.botonIniciar.config(text="Iniciar sistema")
            self.label_info_roscore.config(text="Roscore no iniciado", width=20, fg="black")
            self.label_info_roscore.update()

        # establece el foco y control loop
        self.botonIniciar.focus_set()
        self.raiz.mainloop()

        '''FIN LAYOUT'''


        '''FUNCIONES ROS'''
    def iniciar(self): # boton iniciar

        ack = mruLab.arranca_roscore()
        print("mruLab.arranca_roscore ack: ", ack)

        if ack == True:
            #self.botonIniciar.config( state="disabled")
            self.label_info_roscore.config(text="Roscore iniciado", width=20, fg="green")
            self.label_info_roscore.update() # actualiza el label
            uri = mruLab.get_ip_rosmaster()
            print ("uri: ", uri)
            if uri == None:
                self.label_info_rosmasteruri.config(text= str(variables.rosmaster_uri), width=20, fg="red")
            else:
                self.label_info_rosmasteruri.config(text= str(variables.rosmaster_uri), width=20, fg="green")
            self.label_info_rosmasteruri.update()
            mb.showinfo("Informacion", "Sistema correctamente iniciado")
            self.botonIniciar.config(text="Detener sistema", command = self.detener_roscore)
            #cuando lo lanzas puedes detener sistema (roscore) o salir y matar cualquier proceso que este corriendo
        else:
            self.botonIniciar.config(text="Iniciar sistema", state="normal")
            self.label_info_roscore.config(text="Roscore no iniciado", width=20, fg="black")
            self.label_info_roscore.update()
            mb.showerror("Informacion", "Roscore error")

    def detener_roscore(self):
        """ cierra la aplicación y mata roscore
        -mata roscore si esta activo"""
        try:
            #detener roscore si esta activo
            subprocess.run(
                ["killall", "roscore"],
                stdout=subprocess.DEVNULL,
                #stderr=subprocess.DEVNULL,
                check=False
            )
            self.botonIniciar.config(text="Iniciar sistema", state="normal")
            self.label_info_roscore.config(text="Roscore no iniciado", width=20, fg="black")
            self.label_info_roscore.update()
            self.label_info_rosmasteruri.config(text="---------", bg="white",fg="black")
            self.label_info_rosmasteruri.update()
        except Exception as e:
            print("error al ejecutar killall roscore: ", e)


    def salir(self):
        """ cierra la aplicación y mata todos los procesos ROS
        - mata roslaunch y todos sus hijos
        - mata roscore si esta activo
        - cierra la ventana
        """
        mb.showinfo("SALIR", "Esta accion elimina todos los procesos ROS")

        try:
            # Mata roslaunch y todos sus procesos hijos (nodos)
            subprocess.run(
                ["killall", "roslaunch"],
                stdout=subprocess.DEVNULL,
                #stderr=subprocess.DEVNULL,
                check=False
            )
        except Exception as e:
            print("error al ejecutar killall roslaunch:", e)

        try:
            #detener roscore si esta activo
            subprocess.run(
                ["killall", "roscore"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False
            )
        except Exception as e:
            print("error al ejecutar killall roscore: ", e)
        try:
            # Cierre ordenado de la ventana raiz
            self.raiz.quit()
            self.raiz.destroy()
        except Exception as e:
            print("error al cerrar la ventana:", e)



    """UR3e------------------------------------------------------------------------------------------"""

    #COMO PARENT
    def lanzarRobotUr3e_api(self):
        cli_args = [
            '/home/master/catkin_ws/src/Universal_Robots_ROS_Driver/ur_robot_driver/launch/ur3e_bringup.launch',
            'robot_ip:=192.168.0.80',
            'kinematics_config:=/home/master/catkin_ws/src/Universal_Robots_ROS_Driver/ur_calibration/etc/ur3e_calibration.yaml'
        ]

        #self.ur3e_parent = mruLab.lanzar_roslaunch_api(cli_args) #parent - no bloqueante
        variables.ur3e_parent = mruLab.lanzar_roslaunch_api(cli_args)
        if variables.ur3e_parent is None:
            raise RuntimeError("lanzar_roslaunch_api no devolvió un ROSLaunchParent")

        # Si llegamos aquí, ROSLaunchParent está activo
        print("ROSLaunchParent arrancado correctamente")

        # Actualizar GUI inmediatamente
        self.botonLanzarUr3e.config(text="◼︎ Ur3e", command=self.pararRobotUr3e)
        self.label_ur3e_ip.config(text=variables.ur3e_ip, width=40, fg="green")
        self.botonHomeUr3e.config(text="Home el UR3e", state="normal")
        self.botonHomeUr3e.update()
        self.botonPose1Ur3e.config(text="Pose 1 UR3e", state="normal")
        self.botonPose1Ur3e.update()
        self.label_ur3e_info.config(text="roslaunch arrancado correctamente", width=120, fg="black")
        variables.robot_ur3e_on = True
        self.checkbutton_ur3e.select()
        self.checkbutton_ur3e.config(state="normal")
        # =========================================================
        proc = mruLab.ejecutar_rostopic_cli("rostopic echo -n 1 /joint_states/position")
        line = proc.stdout.readline() #LO LANZAMOS UNA PRIMERA VEZ PARA QUE NADA MAS LANZAR Y MUESTRE LA PRIMERA LINEA
        self.label_ur3e_jointstate_info.config(text=line.strip(), width=120,fg="black")
        self.label_ur3e_jointstate_info.update()
        (
            self.ur3e_joint_proc,
            self.ur3e_joint_queue,
            self.ur3e_joint_stop
        ) = mruLab.lanzar_rostopic_stream("rostopic echo /joint_states/position") #los objetos del stream no los hago globales

        # inicializamos la variable que guarda el último valor -  iniciada en settings (es global)
        #variables.ur3e_joint_last_value = None
        self.actualizar_jointstates_UR3E()  # arranca el after // CADA 15 SEGS SE ACTUALIZAN LOS VALORES
        # =========================================================
        #label_ur3e_wrench_info
        proc2 = mruLab.ejecutar_rostopic_cli("rostopic echo -n 1 /wrench/wrench")
        lineas = []
        while True:
            line = proc2.stdout.readline()
            if not line:
                break
            line = line.strip()
            if line == "---":  # Ignorar separador final
                continue
            if line:  # solo líneas no vacías
                lineas.append(line)
        # Ahora lineas:
        # ['force:', 'x: -14.65', 'y: -9.49', 'z: 16.90', 'torque:', 'x: -0.15', 'y: 0.07', 'z: 0.28']
        # Separar force y torque
        force_vals = []
        torque_vals = []
        current = None

        for l in lineas:
            if l.startswith("force:"):
                current = force_vals
            elif l.startswith("torque:"):
                current = torque_vals
            else:
                # quitar nombre y tomar solo el valor
                val = l.split(":")[1].strip()
                current.append(val)

        # Crear texto compacto
        texto = f"force: {' '.join(force_vals)}\ntorque: {' '.join(torque_vals)}"

        # Actualizar label
        self.label_ur3e_wrench_info.config(text=texto, width=120, fg="black")
        self.label_ur3e_wrench_info.update()
        self.ur3e_wrench_proc, self.ur3e_wrench_queue, self.ur3e_wrench_stop = \
            mruLab.lanzar_rostopic_stream("rostopic echo /wrench/wrench")

        self.actualizar_wrench_UR3E()  # arranca after loop

    def actualizar_jointstates_UR3E(self):
        if not hasattr(self, "ur3e_joint_queue"):
            return

        while not self.ur3e_joint_queue.empty():
            val = self.ur3e_joint_queue.get()
            if val != "---":
                variables.ur3e_joint_last_value = val

        if variables.ur3e_joint_last_value is not None:
            self.label_ur3e_jointstate_info.config(text=variables.ur3e_joint_last_value,width=120,fg="black")

        self.ur3e_after_id = self.raiz.after(15000, self.actualizar_jointstates_UR3E)
        #no la hago global pq es un id interno

    def actualizar_wrench_UR3E(self):
        if not hasattr(self, "ur3e_wrench_queue"):
            return

        # acumulador de mensaje
        mensaje = []

        while not self.ur3e_wrench_queue.empty():
            line = self.ur3e_wrench_queue.get()
            line = line.strip()
            if not line:
                continue
            if line == "---":  # fin de un mensaje
                # parsear mensaje completo
                force_vals, torque_vals = [], []
                current = None
                for l in mensaje:
                    if l.startswith("force:"):
                        current = force_vals
                    elif l.startswith("torque:"):
                        current = torque_vals
                    else:
                        if ":" in l and current is not None:
                            val = l.split(":", 1)[1].strip()
                            current.append(val)
                variables.ur3e_wrench_last_value = f"force: {' '.join(force_vals)}\ntorque: {' '.join(torque_vals)}"
                mensaje = []  # limpiar acumulador
            else:
                mensaje.append(line)

        # actualizar GUI
        if variables.ur3e_wrench_last_value is not None:
            self.label_ur3e_wrench_info.config(
                text=variables.ur3e_wrench_last_value,
                width=120,
                fg="black"
            )

        # reprogramar after
        self.ur3e_wrench_after_id = self.raiz.after(15000, self.actualizar_wrench_UR3E)


    def pararRobotUr3e(self):
        # >>> PARAR STREAM /joint_states
        if hasattr(self, "ur3e_after_id"):
            self.raiz.after_cancel(self.ur3e_after_id)
            del self.ur3e_after_id

        # parar stream
        if hasattr(self, "ur3e_joint_stop"):
            self.ur3e_joint_stop.set()
            self.ur3e_joint_proc.terminate()
            del self.ur3e_joint_stop
            del self.ur3e_joint_proc
            del self.ur3e_joint_queue
            variables.ur3e_joint_last_value = None
        # ============================================
        # >>> PARAR STREAM /wrench
        if hasattr(self, "ur3e_wrench_after_id"):
            self.raiz.after_cancel(self.ur3e_wrench_after_id)
            del self.ur3e_wrench_after_id

        if hasattr(self, "ur3e_wrench_stop"):
            self.ur3e_wrench_stop.set()
            self.ur3e_wrench_proc.terminate()
            del self.ur3e_wrench_stop
            del self.ur3e_wrench_proc
            del self.ur3e_wrench_queue
            variables.ur3e_wrench_last_value = None
        # ============================================
        mruLab.parar_roslaunch_api(variables.ur3e_parent)
        variables.ur3e_parent = None
        self.label_ur3e_ip.config(text=variables.ur3e_ip, width=40, fg="black")
        self.botonLanzarUr3e.config(text="▶  UR3e", command=self.lanzarRobotUr3e_api)
        self.botonLanzarUr3e.update()
        self.botonHomeUr3e.config(state="disabled")
        self.botonHomeUr3e.update()
        self.botonPose1Ur3e.config(state="disabled")
        self.botonPose1Ur3e.update()
        self.label_ur3e_info.config(text="roslaunch detenido", width=120, fg="black")
        self.label_ur3e_jointstate_info.config(text="topic /joint_states", width=120, fg="black")
        self.label_ur3e_jointstate_info.update()
        self.label_ur3e_wrench_info.config(text="topic /wrench", width=120, fg="black")
        self.label_ur3e_wrench_info.update()
        self.checkbutton_ur3e.deselect() #dsacivar
        self.checkbutton_ur3e.config(state="normal")

    #FUNCION SIN COMPROBAR POS ANTES DE LANZAR > se lanza si o si
    #NO SE DESABILITA EL BOTON, PUEDES LANZAR TANTAS VECES COMO QUEIRAS MIENTRAS UR3E LANZADO
    def homeRobotUr3e(self):
        pose_home = variables.ur3e_pose_home
        lanzar= mruLab.lanzar_movej(
            f"rostopic pub -1 /ur_hardware_interface/script_command "
            f"std_msgs/String "
            f"\"data: 'movej([{pose_home}], a=1.2, v=0.25)'\""
        )

        print("MoveJ lanzado:", lanzar)


    def pose1RobotUr3e(self):
        pose_1 = variables.ur3e_pose_1
        lanzar= mruLab.lanzar_movej(
            f"rostopic pub -1 /ur_hardware_interface/script_command "
            f"std_msgs/String "
            f"\"data: 'movej([{pose_1}], a=1.2, v=0.25)'\""
        )
        print("MoveJ lanzado:", lanzar)


    def calibrarRobotUr3e(self):
        # argumentos del roslaunch, tal como los pusiste
        cli_args = [
            '/home/master/catkin_ws/src/Universal_Robots_ROS_Driver/ur_calibration/launch/calibration_correction.launch',
            'robot_ip:=192.168.0.80',
            'target_filename:="/home/master/catkin_ws/src/Universal_Robots_ROS_Driver/ur_calibration/etc/ur3e_calibration.yaml"'
        ]

        # intentar encontrar el paquete ur_calibration
        try:
            res = subprocess.run(
                ["rospack", "find", "ur_calibration"],
                capture_output=True,
                text=True,
                check=True
            )
            package_path = res.stdout.strip()

            # construir ruta al YAML dentro del paquete
            yaml_path = os.path.join(package_path, "etc", "ur3e_calibration.yaml")

            # si el YAML existe, no hacemos nada
            if os.path.isfile(yaml_path):
                print(f"Archivo de calibración encontrado: {yaml_path}")
                return  # no lanzamos roslaunch CIERRO FUNCION

            # si no existe, lanzamos roslaunch
            print(f"Archivo de calibración NO encontrado, lanzando roslaunch: {yaml_path}")

        except Exception as e:
            # si no se encuentra el paquete, también lanzamos el roslaunch
            print("Paquete ur_calibration NO encontrado, lanzando roslaunch de calibración...")

        # lanzar roslaunch (no bloqueante)
        self.ur3e_calibration_parent = mruLab.lanzar_roslaunch_api(cli_args)
        if self.ur3e_calibration_parent is None:
            raise RuntimeError("lanzar_roslaunch_api no devolvió un ROSLaunchParent")

        print("ROSLaunch de calibración arrancado correctamente")




    """UR5e------------------------------------------------------------------------------------------"""
    def lanzarRobotUr5e_api(self):
        cli_args = [
            '/home/master/catkin_ws/src/Universal_Robots_ROS_Driver/ur_robot_driver/launch/ur5e_bringup.launch',
            'robot_ip:=192.168.0.90',
            'kinematics_config:=/home/master/catkin_ws/src/Universal_Robots_ROS_Driver/ur_calibration/etc/ur5e_calibration.yaml'
        ]

        variables.ur5e_parent = mruLab.lanzar_roslaunch_api(cli_args) #parent - no bloqueante

        if variables.ur5e_parent is None:
            raise RuntimeError("lanzar_roslaunch_api no devolvió un ROSLaunchParent")

        # Si llegamos aquí, ROSLaunchParent está activo
        print("ROSLaunchParent arrancado correctamente")

        # Actualizar GUI inmediatamente
        self.botonLanzarUr5e.config(text="◼︎ Ur5e", command=self.pararRobotUr5e)
        self.label_ur5e_ip.config(text=variables.ur5e_ip, width=40, fg="green")
        self.botonHomeUr5e.config(text="Home el UR5e", state="normal")
        self.botonHomeUr5e.update()
        self.botonPose1Ur5e.config(text="Pose 1 UR5e", state="normal")
        self.botonPose1Ur5e.update()
        self.label_ur5e_info.config(text="roslaunch arrancado correctamente", width=120, fg="black")
        variables.robot_ur5e_on = True
        self.checkbutton_ur5e.select()
        self.checkbutton_ur5e.config(state="normal")
        # =========================================================
        proc = mruLab.ejecutar_rostopic_cli("rostopic echo -n 1 /joint_states/position")
        line = proc.stdout.readline() #LO LANZAMOS UNA PRIMERA VEZ PARA QUE NADA MAS LANZAR Y MUESTRE LA PRIMERA LINEA
        self.label_ur5e_jointstate_info.config(text=line.strip(), width=120,fg="black")
        self.label_ur5e_jointstate_info.update()
        (
            self.ur5e_joint_proc,
            self.ur5e_joint_queue,
            self.ur5e_joint_stop
        ) = mruLab.lanzar_rostopic_stream("rostopic echo /joint_states/position")

        # inicializamos la variable que guarda el último valor -  iniciada en settings (es global)
        #variables.ur5e_joint_last_value = None
        self.actualizar_jointstates_UR5E()  # arranca el after // CADA 15 SEGS SE ACTUALIZAN LOS VALORES
        # =========================================================
        #label_ur5e_wrench_info
        proc2 = mruLab.ejecutar_rostopic_cli("rostopic echo -n 1 /wrench/wrench")
        lineas = []
        while True:
            line = proc2.stdout.readline()
            if not line:
                break
            line = line.strip()
            if line == "---":  # Ignorar separador final
                continue
            if line:  # solo líneas no vacías
                lineas.append(line)
        # Separar force y torque
        force_vals = []
        torque_vals = []
        current = None

        for l in lineas:
            if l.startswith("force:"):
                current = force_vals
            elif l.startswith("torque:"):
                current = torque_vals
            else:
                # quitar nombre y tomar solo el valor
                val = l.split(":")[1].strip()
                current.append(val)

        # Crear texto compacto
        texto = f"force: {' '.join(force_vals)}\ntorque: {' '.join(torque_vals)}"

        # Actualizar label
        self.label_ur5e_wrench_info.config(text=texto, width=120, fg="black")
        self.label_ur5e_wrench_info.update()
        self.ur5e_wrench_proc, self.ur5e_wrench_queue, self.ur5e_wrench_stop = \
            mruLab.lanzar_rostopic_stream("rostopic echo /wrench/wrench")

        self.actualizar_wrench_UR5E()  # arranca after loop

    def actualizar_jointstates_UR5E(self):
        if not hasattr(self, "ur5e_joint_queue"):
            return

        while not self.ur5e_joint_queue.empty():
            val = self.ur5e_joint_queue.get()
            if val != "---":
                variables.ur5e_joint_last_value = val

        if variables.ur5e_joint_last_value is not None:
            self.label_ur5e_jointstate_info.config(text=variables.ur5e_joint_last_value,width=120,fg="black")

        self.ur5e_after_id = self.raiz.after(15000, self.actualizar_jointstates_UR5E)

    def actualizar_wrench_UR5E(self):
        if not hasattr(self, "ur5e_wrench_queue"):
            return

        # acumulador de mensaje
        mensaje = []

        while not self.ur5e_wrench_queue.empty():
            line = self.ur5e_wrench_queue.get()
            line = line.strip()
            if not line:
                continue
            if line == "---":  # fin de un mensaje
                # parsear mensaje completo
                force_vals, torque_vals = [], []
                current = None
                for l in mensaje:
                    if l.startswith("force:"):
                        current = force_vals
                    elif l.startswith("torque:"):
                        current = torque_vals
                    else:
                        if ":" in l and current is not None:
                            val = l.split(":", 1)[1].strip()
                            current.append(val)
                variables.ur5e_wrench_last_value = f"force: {' '.join(force_vals)}\ntorque: {' '.join(torque_vals)}"
                mensaje = []  # limpiar acumulador
            else:
                mensaje.append(line)

        # actualizar GUI
        if variables.ur5e_wrench_last_value is not None:
            self.label_ur5e_wrench_info.config(
                text=variables.ur5e_wrench_last_value,
                width=120,
                fg="black"
            )

        # reprogramar after
        self.ur5e_wrench_after_id = self.raiz.after(15000, self.actualizar_wrench_UR5E)

    def pararRobotUr5e(self):
        # >>> PARAR STREAM /joint_states
        if hasattr(self, "ur5e_joint_stop") and hasattr(self, "ur5e_joint_proc"):
            self.ur5e_joint_stop.set()  # dice al thread que termine
            self.ur5e_joint_proc.terminate()  # mata rostopic echo
            del self.ur5e_joint_stop
            del self.ur5e_joint_proc
            if hasattr(self, "ur5e_joint_queue"):
                del self.ur5e_joint_queue
            variables.ur5e_joint_last_value = None  # limpia la GUI
        # ============================================
        # >>> PARAR STREAM /wrench
        if hasattr(self, "ur5e_wrench_after_id"):
            self.raiz.after_cancel(self.ur5e_wrench_after_id)
            del self.ur5e_wrench_after_id

        if hasattr(self, "ur5e_wrench_stop"):
            self.ur5e_wrench_stop.set()
            self.ur5e_wrench_proc.terminate()
            del self.ur5e_wrench_stop
            del self.ur5e_wrench_proc
            del self.ur5e_wrench_queue
            variables.ur5e_wrench_last_value = None
        # ============================================
        mruLab.parar_roslaunch_api(variables.ur5e_parent)
        variables.ur5e_parent= None
        self.label_ur5e_ip.config(text=variables.ur5e_ip, width=40, fg="black")
        self.botonLanzarUr5e.config(text="▶  UR5e", command=self.lanzarRobotUr5e_api)
        self.botonLanzarUr5e.update()
        self.botonPose1Ur5e.config(state="disabled")
        self.botonPose1Ur5e.update()
        self.botonHomeUr5e.config(state="disabled")
        self.botonHomeUr5e.update()
        self.label_ur5e_info.config(text="roslaunch detenido", width=120, fg="black")
        self.label_ur5e_jointstate_info.config(text="topic /joint_states", width=120, fg="black")
        self.label_ur5e_jointstate_info.update()
        self.label_ur5e_wrench_info.config(text="topic /wrench", width=120, fg="black")
        self.label_ur5e_wrench_info.update()
        self.checkbutton_ur5e.deselect() #dsacivar
        self.checkbutton_ur5e.config(state="normal")

    #FUNCION SIN COMPROBAR POS ANTES DE LANZAR > se lanza si o si
    #NO SE DESABILITA EL BOTON, PUEDES LANZAR TANTAS VECES COMO QUIERAS MIENTRAS UR3E LANZADO (roslaunch)
    def homeRobotUr5e(self):
        pose_home = variables.ur5e_pose_home
        lanzar= mruLab.lanzar_movej(
            f"rostopic pub -1 /ur_hardware_interface/script_command "
            f"std_msgs/String "
            f"\"data: 'movej([{pose_home}], a=1.2, v=0.25)'\""
        )

        print("MoveJ lanzado:", lanzar)

    def pose1RobotUr5e(self):
        pose_1 = variables.ur5e_pose_1
        lanzar= mruLab.lanzar_movej(
            f"rostopic pub -1 /ur_hardware_interface/script_command "
            f"std_msgs/String "
            f"\"data: 'movej([{pose_1}], a=1.2, v=0.25)'\""
        )
        print("MoveJ lanzado:", lanzar)

    def calibrarRobotUr5e(self):
        # argumentos del roslaunch, tal como los pusiste
        cli_args = [
            '/home/master/catkin_ws/src/Universal_Robots_ROS_Driver/ur_calibration/launch/calibration_correction.launch',
            'robot_ip:=192.168.0.90',
            'target_filename:="/home/master/catkin_ws/src/Universal_Robots_ROS_Driver/ur_calibration/etc/ur5e_calibration.yaml"'
        ]

        # intentar encontrar el paquete ur_calibration
        try:
            res = subprocess.run(
                ["rospack", "find", "ur_calibration"],
                capture_output=True,
                text=True,
                check=True
            )
            package_path = res.stdout.strip()

            # construir ruta al YAML dentro del paquete
            yaml_path = os.path.join(package_path, "etc", "ur5e_calibration.yaml")

            # si el YAML existe, no hacemos nada
            if os.path.isfile(yaml_path):
                print(f"Archivo de calibración encontrado: {yaml_path}")
                return  # no lanzamos roslaunch CIERRO FUNCION

            # si no existe, lanzamos roslaunch
            print(f"Archivo de calibración NO encontrado, lanzando roslaunch: {yaml_path}")

        except Exception as e:
            # si no se encuentra el paquete, también lanzamos el roslaunch
            print("Paquete ur_calibration NO encontrado, lanzando roslaunch de calibración...")

        # lanzar roslaunch (no bloqueante)
        self.ur5e_calibration_parent = mruLab.lanzar_roslaunch_api(cli_args)
        if self.ur5e_calibration_parent is None:
            raise RuntimeError("lanzar_roslaunch_api no devolvió un ROSLaunchParent")

        print("ROSLaunch de calibración arrancado correctamente")



    """DUAL------------------------------------------------------------------------------------------"""

    def lanzaDualRobots_api(self):
        cli_args = [
            '/home/master/catkin_ws/src/ur_workcell/launch/dual_robot_bringup.launch'
        ]
        variables.dual_parent = mruLab.lanzar_roslaunch_api(cli_args)  # parent - no bloqueante

        if variables.dual_parent is None:
            raise RuntimeError("lanzar_roslaunch_api no devolvió un ROSLaunchParent")

        # Si llegamos aquí, ROSLaunchParent está activo
        print("ROSLaunchParent arrancado correctamente")

        # Actualizar GUI inmediatamente
        self.botonLanzardual.config(text="◼︎ UR5e and Ur3e", command=self.pararDualRobot)
        self.label_dual_ip.config(text=variables.ur5e_ip + " & " + variables.ur3e_ip, width=40, fg="green")
        self.botonDualHomeUR3e.config(text="Home el UR3e", state="normal")
        self.botonDualHomeUR3e.update()
        self.botonDualHomeUR5e.config(text="Home el UR5e", state="normal")
        self.botonDualHomeUR5e.update()
        self.botonDualPose1UR3e.config(state="normal")
        self.botonDualPose1UR3e.update()
        self.botonDualPose1UR5e.config(state="normal")
        self.botonDualPose1UR5e.update()
        self.label_dual_info.config(text="roslaunch arrancado correctamente", width=120, fg="black")
        variables.robot_ur5e_on = True
        variables.robot_ur3e_on = True
        self.checkbutton_ur3e.select()
        self.checkbutton_ur3e.config(state="normal")
        self.checkbutton_ur5e.select()
        self.checkbutton_ur5e.config(state="normal")
        # =========================================================
        #STREAM UR3E
        proc_ur3e = mruLab.leer_topic_cli("rostopic echo /ur3e/joint_states/position")
        line = proc_ur3e.stdout.readline() #LO LANZAMOS UNA PRIMERA VEZ PARA QUE NADA MAS LANZAR Y MUESTRE LA PRIMERA LINEA
        self.label_ur3e_jointstate_info.config(text=line.strip(), width=120,fg="black")
        self.label_ur3e_jointstate_info.update()
        (
            self.ur3e_joint_proc,
            self.ur3e_joint_queue,
            self.ur3e_joint_stop
        ) = mruLab.lanzar_rostopic_stream("rostopic echo /ur3e/joint_states/position")

        self.actualizar_jointstates_UR3E()  # arranca el after // CADA 15 SEGS SE ACTUALIZAN LOS VALORES
        # =========================================================
        #STREAM UR5E
        proc_ur5e = mruLab.leer_topic_cli("rostopic echo /ur5e/joint_states/position")
        line = proc_ur5e.stdout.readline() #LO LANZAMOS UNA PRIMERA VEZ PARA QUE NADA MAS LANZAR Y MUESTRE LA PRIMERA LINEA
        self.label_ur5e_jointstate_info.config(text=line.strip(), width=120,fg="black")
        self.label_ur5e_jointstate_info.update()
        (
            self.ur5e_joint_proc,
            self.ur5e_joint_queue,
            self.ur5e_joint_stop
        ) = mruLab.lanzar_rostopic_stream("rostopic echo /ur5e/joint_states/position")

        self.actualizar_jointstates_UR5E()  # arranca el after // CADA 15 SEGS SE ACTUALIZAN LOS VALORES
        # =========================================================
        # WRENCH NO LO TOCO PQ ME BLOQUEA, POR EL FORMATO NO ES UNA LINEA COMO JOINT_STATES


    def pararDualRobot(self):
        # >>> PARAR STREAM /joint_states
        # ---------- UR3E ----------
        if hasattr(self, "ur3e_after_id"):
            self.raiz.after_cancel(self.ur3e_after_id)
            del self.ur3e_after_id

        # parar stream
        if hasattr(self, "ur3e_joint_stop"):
            self.ur3e_joint_stop.set()
            self.ur3e_joint_proc.terminate()
            del self.ur3e_joint_stop
            del self.ur3e_joint_proc
            del self.ur3e_joint_queue

            variables.ur3e_joint_last_value = None

        # ---------- UR5E ----------
        if hasattr(self, "ur5e_after_id"):
            self.raiz.after_cancel(self.ur5e_after_id)
            del self.ur5e_after_id

        if hasattr(self, "ur5e_joint_stop"):
            self.ur5e_joint_stop.set()
            self.ur5e_joint_proc.terminate()
            del self.ur5e_joint_stop
            del self.ur5e_joint_proc
            del self.ur5e_joint_queue

            variables.ur5e_joint_last_value = None

        mruLab.parar_roslaunch_api(variables.dual_parent)
        variables.dual_parent = None
        self.label_dual_ip.config(text=variables.ur5e_ip + " & " + variables.ur3e_ip, width=40, fg="black")
        self.botonLanzardual.config(text="▶  UR5e and Ur3e", command=self.lanzaDualRobots_api)
        self.botonLanzardual.update()
        self.botonDualHomeUR3e.config(state="disabled")
        self.botonDualHomeUR3e.update()
        self.botonDualHomeUR5e.config(state="disabled")
        self.botonDualHomeUR5e.update()
        self.botonDualPose1UR3e.config(state="disabled")
        self.botonDualPose1UR5e.config(state="disabled")
        self.botonDualPose1UR3e.update()
        self.botonDualPose1UR5e.update()
        self.label_dual_info.config(text="roslaunch detenido", width=120, fg="black")
        variables.robot_ur5e_on = True
        variables.robot_ur3e_on = True
        self.label_ur3e_jointstate_info.config(text="topic /joint_states", width=120, fg="black")
        self.label_ur3e_jointstate_info.update()
        self.label_ur5e_jointstate_info.config(text="topic /joint_states", width=120, fg="black")
        self.label_ur5e_jointstate_info.update()
        self.checkbutton_ur3e.deselect()  # desactivar
        self.checkbutton_ur3e.config(state="normal")
        self.checkbutton_ur5e.deselect()  # desactivar
        self.checkbutton_ur5e.config(state="normal")

    #FUNCION HOME SIN COMPROBACION DE LA POS ACTUAL
    def homeDualRobotUr3e(self):
        pose_home = variables.ur3e_pose_home
        lanzar = mruLab.lanzar_movej(
            "rostopic pub -1 /ur3e/ur_hardware_interface/script_command "
            "std_msgs/String "
            f"\"data: 'movej([{pose_home}], a=1.2, v=0.25)'\""
        )
        print("MoveJ lanzado:", lanzar)


    ###FUNCION HOME SIN COMPROBACION DE LA POS ACTUAL
    def homeDualRobotUr5e(self):
        pose_home = variables.ur5e_pose_home
        lanzar = mruLab.lanzar_movej(
            "rostopic pub -1 /ur5e/ur_hardware_interface/script_command "
            "std_msgs/String "
            f"\"data: 'movej([{pose_home}], a=1.2, v=0.25)'\""
        )
        print("MoveJ lanzado:", lanzar)

    def pose1DualRobotUr3e(self):
        pose_1 = variables.ur3e_pose_1
        lanzar= mruLab.lanzar_movej(
            f"rostopic pub -1 /ur3e/ur_hardware_interface/script_command "
            f"std_msgs/String "
            f"\"data: 'movej([{pose_1}], a=1.2, v=0.25)'\""
        )
        print("MoveJ lanzado:", lanzar)

    def pose1DualRobotUr5e(self):
        pose_1 = variables.ur5e_pose_1
        lanzar= mruLab.lanzar_movej(
            f"rostopic pub -1 /ur5e/ur_hardware_interface/script_command "
            f"std_msgs/String "
            f"\"data: 'movej([{pose_1}], a=1.2, v=0.25)'\""
        )
        print("MoveJ lanzado:", lanzar)


    """ONROBOT------------------------------------------------------------------------------------------"""

    def browserOnRobot1(self):
        mruLab.abrir_ip_en_browser("192.168.0.103")

    def lanzarOnRobot1(self):
        #TODO: lanzar el rosrun del ejecutable para iniciar el nodo del sensor de fuerzas
        self.label_onrobot1_ip.config(text=variables.onrobot1_ip, width=40, fg="green")
        self.label_onrobot1_ip.update()

    def PublicarFuerzasOnRobot1(self):
        self.iniciar() #el roscore tiene que estar arctivo para poder seguir
        # Lanzar el source de ROS
        ok = mruLab.ejecutar_comando_terminal("bash -c 'source ~/catkin_ws/devel/setup.bash'")
        if ok:
            print("Entorno ROS cargado correctamente")
            cmd = "rosrun force_sensor_node force_sensor_node 192.168.0.103"
            self.force_process = mruLab.ejecutar_rosrun(cmd)

            if self.force_process is None:
                raise RuntimeError("lanzar_rosrun no devolvió ningún proceso")

            # ¿El proceso sigue vivo?
            if self.force_process.poll() is not None:
                # El proceso terminó inmediatamente → error
                exit_code = self.force_process.poll()
                raise RuntimeError(f"rosrun terminó prematuramente (exit code {exit_code})")

            # Si llegamos aquí, el roslaunch está activo
            print(f"rosrun arrancado correctamente (PID={self.force_process.pid})")
            self.botonPublicarFuerzasonrobot1.config(text="◼︎ Detener publicación",
                                                     command=self.pararPublicarFuerzasOnRobot1)
            self.botonPublicarFuerzasonrobot1.update()
            self.label_onrobot1_info.config(text="OnRobot1 publicando fuerzas")
            self.label_onrobot1_info.update()
            self.checkbutton_forcesensor1.select()
            self.checkbutton_forcesensor1.config(state="normal")

        else:
            print("Error cargando entorno ROS")

    def pararPublicarFuerzasOnRobot1(self):
        mruLab.parar_rosrun(self.force_process)
        self.force_process = None
        print("rosrun parado")
        self.botonPublicarFuerzasonrobot1.config(text="▶  Publicar Fuerzas", command=self.PublicarFuerzasOnRobot1)
        self.botonPublicarFuerzasonrobot1.update()
        self.label_onrobot1_info.config(text="Publicación detenida")
        self.label_onrobot1_info.update()
        self.checkbutton_forcesensor1.deselect()
        self.checkbutton_forcesensor1.config(state="normal")


    """OPTITRACK------------------------------------------------------------------------------------------"""

    #PARENT:
    def lanzarVRPN_api(self):
        cli_args = [
            '/opt/ros/noetic/share/vrpn_client_ros/launch/sample.launch',
            'server:=192.168.0.107'
        ]
        self.vrpn_parent_optitrack = mruLab.lanzar_roslaunch_api(cli_args)

        if self.vrpn_parent_optitrack is None:
            raise RuntimeError("lanzar_roslaunch_api no devolvió un ROSLaunchParent")

        # Si llegamos aquí, ROSLaunchParent está activo
        print("vrpn lanzado correctamente")

        self.botonLanzaroptitrack.config(text="◼︎ Optitrack", command=self.pararVRPN)
        self.botonLanzaroptitrack.update()
        self.label_statusoptitrack_info.config(text=f"vrpn arrancado correctamente", width=120, fg="black")
        self.botonBodyRigidsoptitrack.config(text="Body Rigids", state="normal")
        self.checkbutton_optitrack.select()
        self.checkbutton_optitrack.config(state="normal")

    def leerbodyrigids(self):
        try:
            proc = mruLab.ejecutar_rostopic_cli("rostopic list | grep vrpn")
            stdout, stderr = proc.communicate() #recoges texto y error si hay

            # Procesar salida
            topics_vrpn = stdout.strip().splitlines()
            print(topics_vrpn)

            # Si no se detecta ningún body rigid
            if not topics_vrpn:
                self.label_statusoptitrack_info.config(
                    text="No se ha detectado ningún body rigid",
                    fg="red"
                )
            else:
                topics = [t.split("/")[-2] for t in topics_vrpn]
                self.label_statusoptitrack_info.config(
                    text=", ".join(topics),
                    fg="black"
                )

        except Exception as e:
            print("Error al leer body rigids:", e)
            self.label_statusoptitrack_info.config(
                text="No se ha detectado ningún body rigid",
                fg="red"
            )

        self.label_statusoptitrack_info.update()

    def pararVRPN(self):
        mruLab.parar_roslaunch_api(self.vrpn_parent_optitrack)
        self.botonLanzaroptitrack.config(text="▶  Optitrack", command=self.lanzarVRPN_api)
        self.botonLanzaroptitrack.update()
        self.label_statusoptitrack_info.config(text="vrpn detenido", width=120, fg="black")
        self.botonBodyRigidsoptitrack.config(text="Body Rigids", state="disabled")
        self.checkbutton_optitrack.deselect() #dsacivar
        self.checkbutton_optitrack.config(state="normal")

def main():
    mi_app = guiMain()
    return 0


if __name__ == '__main__':
    main()
