import time
import random

jugador = {"nombre": "José Luis", "salud": 100, "ataque": 25, "inventario": ["poción"]}
bicho = {'nombre': "Agencia Tributaria", 'salud': 100, 'ataque': 15}

while True:
    print("=========================================================================")
    print("1. Explorar | 2. Visitar el Hospital de Torremolinos | 3. Trabajar | 4. Salir")
    print("=========================================================================")
    opcion = input("Elige una opción: ")
    
    if opcion == "1":
        print("¡" + jugador["nombre"] + " se va a explorar el mundo adulto!")
        time.sleep(1)
        print("¡Ha aparecido un inspector de la " + bicho["nombre"] + " salvaje!")
        time.sleep(1)
        
        bicho["salud"] = 100 
        
        while True:
            print("\n--- BATALLA FISCAL ---")
            print(jugador["nombre"] + " HP:", jugador["salud"])
            print(bicho["nombre"] + " HP:", bicho["salud"])
            print("1. Atacar | 2. Huir")
            accion = input("¿Qué vas a hacer?: ")
            
            if accion == "1":
                print("¡Intentas mentir a Hacienda")
                bicho["salud"] = bicho["salud"] - jugador["ataque"]
                time.sleep(1)
                
                if bicho["salud"] <= 0:
                    print("¡Has evadido impuestos con éxito! ¡Hacienda ha sido derrotada!")
                    break 
                
                print("¡La Agencia Tributaria te impone una sanción!")
                jugador["salud"] = jugador["salud"] - bicho["ataque"]
                time.sleep(1)
                
                if jugador["salud"] <= 0:
                    print("La Guardia Civil te ha metido en chirona debido a deudas.")
                    break 
                    
            elif accion == "2":
                print("Intentas huir corriendo hacia el bar Manolo...")
                time.sleep(1)
                dado = random.randint(1, 2)
                
                if dado == 1:
                    print("¡Uf! Has conseguido escapar con éxito y te pides una caña y una copa de Bailey")
                    break 
                else:
                    print("¡Oh no! Te has tropezado con una piedra ¡No puedes escapar!")
                    time.sleep(1)
                    
                    print("¡La Agencia Tributaria aprovecha tu tropiezo y se rie de ti sin piedad. Te impone una sanción por evasión de impuestos!")
                    jugador["salud"] = jugador["salud"] - bicho["ataque"]
                    time.sleep(1)
                    
                    if jugador["salud"] <= 0:
                        print("La Guardia Civil te ha metido en chirona debido a deudas.")
                        break 
            else:
                print("Con los nervios no sabes qué hacer y pierdes el turno.")

    if opcion == "2":
        print("Has visitado al Dr. Wan Alberto")
        time.sleep(2)
        print("Te pregunta que si los moratones que te han hecho es por que estas en algun jaleo")
        jugador["salud"] = 100
        time.sleep(3)
        print("Wan Alberto te ha dado un ChupaChups de CocaCola y te ha curao")

    if opcion == "3":
        print("Te has puesto el mono de trabajo de ANDALUZ")
        print("A trabajar se ha dicho...")
        time.sleep(5)
        print("Buena jornada laboral")

    if opcion == "4":
        print("Se esta cerrando el juego...")
        break
