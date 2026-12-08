import re
from functools import lru_cache
import pygame


LANGUAGE_SPANISH = "es"
LANGUAGE_ENGLISH = "en"

_language = LANGUAGE_SPANISH

_TRANSLATIONS = {
    "Iniciar partida": "Start Game",
    "Por desmayarte, la agencia te descontó el 10%": "Due to fainting, the agency deducted 10%",
    "de los créditos que poseías.": "of the credits you had.",
    "Language: English": "Language: English",
    "Idioma: Español": "Language: Spanish",
    "Volver": "Back",
    "RECURSOS": "RESOURCES",
    "Zanahoria": "Carrot",
    "zanahoria": "carrot",
    "Papa": "Potato",
    "papa": "potato",
    "Tomate": "Tomato",
    "tomate": "tomato",
    "Repollo": "Cabbage",
    "repollo": "cabbage",
    "[Nuevo] ": "[New] ",
    "Transforma la": "Turn",
    "chatarra en": "scrap into",
    "Envía el Rover a": "Send the Rover to",
    "explorar Marte y": "explore Mars and",
    "descubrir recursos.": "discover resources.",
    "Construye el centro": "Build the expedition",
    "de expediciones.": "center to get started.",
    "materiales útiles.": "useful materials.",
    "Construye el edificio": "Build the recycling",
    "de reciclaje para": "facility to get",
    "comenzar.": "started.",
    "RECICLAJE": "RECYCLING",
    "Procesando...": "Processing...",
    "Chatarra:": "Scrap:",
    "Faltan": "Remaining",
    "Sin actividad": "No activity",
    "No hay reciclajes": "No recycling",
    "en curso.": "in progress.",
    "Listo para retirar": "Ready to collect",
    "EXPEDICIONES": "EXPEDITIONS",
    "Rover en misión": "Rover on mission",
    "Rover disponible": "Rover available",
    "Faltan": "Remaining",
    "Regreso pendiente": "Return pending",
    "Permite romper muros no muy solidos.": "Allows you to break weak walls.",
    "Espacio vacío - iniciar guardado nuevo": "Empty Slot - Start a New Game",
    "Archivo de guardado no disponible": "Save file unavailable",
    "Continuar - Día": "Continue - Day",
    "Créditos:": "Credits:",
    "Selecciona un guardado": "Select a Save",
    "Haz clic en un guardado.": "Click a save slot.",
    "Nombre del jugador": "Player Name",
    "No tienes maleza para vender.": "You don't have any weeds to sell.",
    "Escribe el nombre de tu personaje.": "Enter your character's name.",
    "Elige tu mascota": "Choose Your Pet",
    "Nombre de tu mascota": "Pet's Name",
    "Perro": "Dog",
    "Gato": "Cat",
    "Siguiente": "Next",
    "Finalizar": "Finish",
    "Enter: continuar | Escape: cancelar": "Enter: continue | Escape: cancel",
    "Haz clic en una imagen o pulsa 1/2": "Click an image or press 1/2",
    "No se pudo abrir la partida:": "Could not open save:",
    "No se pudo iniciar la partida:": "Could not start game:",
    "Iniciar partida": "Start Game",
    "Proyecto Granja": "Farm Project",
    "Guardado": "Save",
    "Día": "Day",
    "Creditos": "Credits",
    "Créditos": "Credits",
    "CRÉDITOS": "CREDITS",
    "Día": "Day",
    "Semillas": "Seeds",
    "Inventario": "Inventory",
    "Créditos acum.": "Total Credits",
    "Tab: cerrar": "Tab: close",
    "Bandeja de entrada": "Inbox",
    "Comprar semillas": "Buy Seeds",
    "E: avanzar día": "E: advance day",
    "exitosa": "successfully",
    "fallida": "failed",
    "E: interactuar con la PC": "E: use the computer",
    "Esc: cerrar / volver": "Esc: close / back",
    "Leer correos (": "Read mail (",
    "No tienes correos": "You have no mail",
    "No tienes cosechas para vender.": "You have no crops to sell.",
    "No tienes créditos suficientes.": "You don't have enough credits.",
    "No tienes materiales para vender.": "You have no materials to sell.",
    "Salida automática": "Automatic exit",
    "Terminal de la colonia": "Colony Terminal",
    "Vender cosechas": "Sell Crops",
    "Vender materiales (5 cr. c/u)": "Sell Materials (5 cr. each)",
    "Volver a la bandeja": "Back to Inbox",
    "< Anterior": "< Previous",
    "< Anterior página": "< Previous Page",
    "Siguiente >": "Next >",
    "Efectos de sonido": "Sound Effects",
    "Salir del juego": "Quit Game",
    "Salida de la cueva": "Cave Exit",
    "Edif.": "Building",
    "Chatarra": "Scrap",
    "Cultivo": "Crop",
    "Cosechable": "Harvestable",
    "Antena": "Antenna",
    "Generador": "Generator",
    "Jugador": "Player",
    "No, volver": "No, Go Back",
    "Sí, salir": "Yes, Quit",
    "¿Salir del juego?": "Quit the game?",
    "Pausa": "Paused",
    "Opciones": "Options",
    "Sonido": "Sound",
    "Controles": "Controls",
    "Música": "Music",
    "Sí": "Yes",
    "No": "No",
    "Aceptar": "Accept",
    "Radar": "Radar",
    "Martillo": "Hammer",
    "Linterna": "Flashlight",
    "W, A, S, D: mover al personaje": "W, A, S, D: move the character",
    "Shift: alternar entre caminar y correr": "Shift: toggle between walking and running",
    "Tab: mostrar u ocultar el inventario": "Tab: show or hide the inventory",
    "G: abrir el árbol de habilidades": "G: open the skill tree",
    "R: mostrar u ocultar el radar (si está desbloqueado)": "R: show or hide the radar (if unlocked)",
    "E: interactuar con objetos y edificios": "E: interact with objects and buildings",
    "Clic izquierdo: seleccionar objetos, parcelas y opciones": "Left click: select items, plots, and options",
    "Clic en una casilla: seleccionar un objeto del inventario": "Click a slot: select an inventory item",
    "E: consultar PC": "E: use the computer",
    "E: consultar mapa": "E: view the map",
    "E: recoger el mate": "E: pick up the mate",
    "E: procesar hasta 20 de chatarra": "E: process up to 20 scrap",
    "E: retirar": "E: collect",
    "Necesitas chatarra": "You need scrap",
    "Arrastra para explorar | E o Esc: cerrar": "Drag to explore | E or Esc: close",
    "Pulsa E o ESC para cerrar": "Press E or Esc to close",
    "Esc: cerrar": "Esc: close",
    "E: interactuar con antena": "E: interact with the antenna",
    "E: revisar generador": "E: inspect the generator",
    "E: revisar el muro": "E: inspect the wall",
    "Entra en la cueva": "Enter the cave",
    "La Antena": "The Antenna",
    "Centro de Datos": "Data Center",
    "Centro de Expediciones": "Expedition Center",
    "Centro de Reciclaje": "Recycling Center",
    "Datos de Antena": "Antenna Data",
    "E: consultar PC": "E: use the computer",
    "Recogiste el mate.": "You picked up the mate.",
    "Salida de la cueva": "Cave Exit",
    "Enviando datos...": "Sending data...",
    "Los datos de hoy ya fueron enviados.": "Today's data has already been sent.",
    "Centro de Datos: COMPLETADO": "Data Center: COMPLETE",
    "Centro de Datos completado. Todos los datos han sido recopilados.": "Data Center complete. All data has been collected.",
    "¡Centro de Datos completado! Todos los datos han sido recopilados. 1000 creditos entregados.": "Data Center complete! All data has been collected. 1,000 credits awarded.",
    "¡Centro de Datos completado! Todos los datos han sido recopilados. 1000 créditos entregados.": "Data Center complete! All data has been collected. 1,000 credits awarded.",
    "Hitos de exploración del Rover": "Rover Exploration Milestones",
    "Colonia Marciana": "Martian Colony",
    "Cráter Jezero": "Jezero Crater",
    "Monte Olimpo": "Mount Olympus",
    "Valles Marineris": "Valles Marineris",
    "Minerales recogidos": "Minerals collected",
    "Muestras de atmósfera": "Atmosphere samples",
    "Muestras de tierra": "Soil samples",
    "TIERRA": "SOIL",
    "ATMÓSFERA": "ATMOSPHERE",
    "MINERALES": "MINERALS",
    "CONFIRMAR ENVIO": "CONFIRM LAUNCH",
    "EN MISIÓN:": "ON MISSION:",
    "ROVER DISPONIBLE": "ROVER AVAILABLE",
    "INFORME DE EXPLORACIÓN": "EXPLORATION REPORT",
    "Consulta tu progreso y completa nuevos hitos.": "Check your progress and complete new milestones.",
    "CENTRO COMPLETADO": "CENTER COMPLETE",
    "CENTRO DE EXPEDICIONES COMPLETADO": "EXPEDITION CENTER COMPLETE",
    "Centro de Expediciones completado. No se pueden enviar más expediciones.": "Expedition Center complete. No more expeditions can be launched.",
    "Reparación de la línea": "Repair the Line",
    "Todas las luces están encendidas.": "All lights are on.",
    "Enciende las seis luces verdes.": "Turn on all six green lights.",
    "Procedimiento de descarga de datos": "Data Download Procedure",
    "Pulsa E para acertar": "Press E to hit the target",
    "Sigue descargando datos.": "Keep downloading data.",
    "Presiona E cuando el punto esté en la zona.": "Press E when the marker is in the zone.",
    "Espera a que el punto vuelva a la zona.": "Wait for the marker to return to the zone.",
    "Datos descargados correctamente.": "Data downloaded successfully.",
    "Datos corruptos. Vuelve a intentarlo.": "Data corrupted. Try again.",
    "Clic para cambiar luces | Esc: salir": "Click to toggle lights | Esc: exit",
    "Minijuego cerrado.": "Minigame closed.",
    "Tu mascota": "Your pet",
    "Gracias por jugar": "Thanks for playing",
    "La misión de la agencia fue un éxito.": "The agency's mission was a success.",
    "La misión de la agencia fue un éxito.": "The agency's mission was a success.",
    "A partir de ahora, queda disfrutar": "Now it's time to enjoy life",
    "Desarrollo y programación": "Development and Programming",
    "Recursos fotográficos": "Photo Credits",
    "Arte y animaciones": "Art and Animations",
    "Música y sonido": "Music and Sound",
    "Herramientas utilizadas": "Tools Used",
    "Gracias especiales": "Special Thanks",
    "Centro de Datos Completado": "Data Center Completed",
    "Créditos Completados": "Credits Completed",
    "Expediciones Completadas": "Expeditions Completed",
    "Generador Completado": "Generator Completed",
    "Reciclaje Completado": "Recycling Completed",
    "Investigación completada": "Research Completed",
    "Estrellas": "Stars",
    "Advertencia de Tormenta": "Storm Warning",
    "Agencia Espacial": "Space Agency",
    "Señor Smith": "Mr. Smith",
    "Veterinario Robert Emmil": "Veterinarian Robert Emmil",
    "Sobre {mascota}": "About {mascota}",
    "Bienvenido a Marte, {jugador}": "Welcome to Mars, {jugador}",
    "Colono": "Colonist",
    "tu mascota": "your pet",
    "mascota": "pet",
    "Pagina": "page",
    "Tutorial 1": "Tutorial 1",
    "Tutorial 2": "Tutorial 2",
    "Seleccione un idioma": "Select a language",
    "Elige tu idioma": "Choose your language",
    "Idioma": "Language",
    "Español": "Spanish",
    "Inglés": "English",
    "Vender malezas (1 cr. c/u) - ": "Sell Weeds (1 cr. each) -",
    "Espacio vacío - iniciar guardado nuevo": "Empty Slot - Start a New Game",
    "Archivo de guardado no disponible": "Save file unavailable",
    "Haz clic en un guardado o pulsa 1, 2 o 3.": "Click a save slot or press 1, 2, or 3.",
    "No tienes créditos suficientes para enviar el Rover.": "You don't have enough credits to launch the rover.",
    "E: confirmar | Esc: cancelar": "E: confirm | Esc: cancel",
    "E: reintentar reparación de línea": "E: retry Line repair",
    "reparada. Energía del generador:": "repaired. Generator power:",
    "esta operando correctamente.": "is operating correctly.",
    "materiales para reparar la línea": "materials to repair Line",
    "materiales para reparar esta línea.": "materials to repair this line.",
    "ya está reparada.": "is already repaired.",
    "ya reparada": "already repaired",
    "Lugar de construcción:": "Building site:",
    "E: lugar de construcción de": "E: build",
    "Interactúa con la línea para reintentar.": "Interact with the line to try again.",
    "No hay un Power pendiente de confirmación.": "There is no power unit waiting for confirmation.",
    "No hay una acción configurada para finalizar el desmayo.": "No action is configured to finish the fainting sequence.",
    "No hay una acción configurada para procesar el desmayo.": "No action is configured to handle fainting.",
    "ESC: abrir o cerrar este menú": "Esc: open or close this menu",
    "Necesitas al menos": "You need at least",
    "No tienes suficientes recursos para desbloquear": "You don't have enough resources to unlock",
    "Primero debes desbloquear": "You must unlock first",
    "Requiere al menos": "Requires at least",
    "el Centro de Datos": "the Data Center",
    "el Centro de Expediciones": "the Expedition Center",
    "estrellas encendidas": "stars lit",
    "estrellas encendidas para comprar": "stars lit to buy",
    "la mejora de Descarga de Datos I": "the Data Download I upgrade",
    "la mejora de Oxígeno Máximo I": "the Maximum Oxygen I upgrade",
    "la mejora de Oxígeno Máximo II": "the Maximum Oxygen II upgrade",
    "la semilla de papa": "the potato seed",
    "la semilla de tomate": "the tomato seed",
    "Semilla de papa": "Potato seed",
    "Semilla de repollo": "Cabbage seed",
    "Semilla de tomate": "Tomato seed",
    "¿Quieres comprarlo?": "Would you like to buy it?",
    "Misión": "Mission",
    "Dificultad": "Difficulty",
    "GENERADOR": "GENERATOR",
    "TIERRA +{}  |  ATMÓSFERA +{}  |  MINERALES +{}": "SOIL +{}  |  ATMOSPHERE +{}  |  MINERALS +{}",
    "Necesitas mejores guantes para recoger chatarra.": "You need reinforced gloves to collect scrap.",
    "Necesitas tener el martillo equipado para romper el muro.": "You need to equip the hammer to break the wall.",
    "Esta parte del muro no parece muy sólida.": "This part of the wall doesn't look very solid.",
    "Rompiste el muro.": "You broke the wall.",
    "Esa semilla todavía está bloqueada.": "That seed is still locked.",
    "El minijuego terminó sin un Power asignado.": "The minigame ended without an assigned power unit.",
    "El archivo de guardado no es válido.": "The save file is invalid.",
    "Correo": "Mail",
    "Cultivos": "Crops",
    "Guantes Reforzados": "Reinforced Gloves",
    "Mejor Expedición": "Better Expedition",
    "Mejor Regadera": "Better Watering Can",
    "Oxígeno Máximo I": "Maximum Oxygen I",
    "Oxígeno Máximo II": "Maximum Oxygen II",
    "Oxígeno Máximo III": "Maximum Oxygen III",
    "Descarga de Datos I": "Data Download I",
    "Descarga de Datos II": "Data Download II",
    "Traje Anti-Tormenta": "Anti-Storm Suit",
    "Ya comprada": "Already purchased",
    "Aumenta el oxígeno máximo en 50.": "Increases maximum oxygen by 50.",
    "Desbloquea el Centro de Datos para enviar datos de antenas.": "Unlocks the Data Center to send antenna data.",
    "Desbloquea el Centro de Reciclaje.": "Unlocks the Recycling Center.",
    "Desbloquea el cultivo de papas.": "Unlocks potato crops.",
    "Desbloquea el cultivo de repollos.": "Unlocks cabbage crops.",
    "Desbloquea el cultivo de tomates.": "Unlocks tomato crops.",
    "Desbloquea las expediciones con el Rover.": "Unlocks Rover expeditions.",
    "Permite recoger chatarra del suelo.": "Allows you to collect scrap from the ground.",
    "Permite romper muros no muy sólidos.": "Allows you to break weak walls.",
    "Permite usar el radar para localizar puntos de interés.": "Allows you to use the radar to locate points of interest.",
    "Protege la zona segura y normaliza el oxígeno durante tormentas.": "Protects the safe zone and stabilizes oxygen during storms.",
    "Reduce a la mitad la duración de nuevas expediciones.": "Halves the duration of new expeditions.",
    "Riega hasta 9 parcelas alrededor de la seleccionada.": "Waters up to 9 plots around the selected one.",
    "Suma 3 al progreso al enviar datos de antena.": "Adds 3 progress when antenna data is sent.",
    "Suma 4 al progreso al enviar datos de antena.": "Adds 4 progress when antenna data is sent.",
    "Una linterna para explorar lugares oscuros.": "A flashlight for exploring dark places.",
    "Tiempo de crecimiento:": "Growing time:",
    "Precio de venta:": "Sale price:",
    "El mate": "The mate",
    "Clic para cambiar luces | Esc: salir": "Click to toggle lights | Esc: exit",
    "E: reparar línea": "E: repair Line",
    "El crecimiento guardado no es válido.": "The saved growth data is invalid.",
    "Energía": "Power",
    "Día": "Day",
    "Créditos": "Credits",
    "Semilla": "Seed",
    "Oxígeno": "Oxygen",
    "Completado": "Complete",
    "Desbloqueado": "Unlocked",
    "Reparación de la linea": "Line Repair",
    "Bloqueado": "Locked",
    "Un mes en Marte": "One month on Mars",
    "Agencia Espasial": "Space Agensy",
    "Numero de cuenta": "Account number",
    "En construcción": "Under construction",
    "E: interactuar con antena": "E: interact with antenna",
    "E: interactuar con rover": "E: interact with rover",
    "Compuestas en OFFBEAT Demo por Charliexover": "Composed in OFFBEAT Demo by Charliexover",
    "Efectos de sonido editados con AudioMass - Audio editor": "Sound effects edited with AudioMass - Audio editor",
    "Fuente: NASA Mars Trek Mars Mapping Portal": "Source: NASA Mars Trek Mars Mapping Portal",
    "Fuente: NASA Science Photojournal": "Source: NASA Science Photojournal",
    "Mapa de la superficie de Marte": "Map of the Martian Surface",
    "Mars in Full View (PIA05049)": "Mars in Full View (PIA05049)",
    "NASA / Jet Propulsion Laboratory (JPL)": "NASA / Jet Propulsion Laboratory (JPL)",
    "NASA / Jet Propulsion Laboratory (JPL) / Cornell University": "NASA / Jet Propulsion Laboratory (JPL) / Cornell University",
    "Visual Studio Code": "Visual Studio Code",
        "La misión de la agencia fue un éxito.": "The agency's mission was a success.",
    "A lo largo de los meses,": "Over the months,",
    "muchos astronautas empezaron a poblar Marte.": "many astronauts began to settle on Mars.",
    "Yo regresé a la Tierra,": "I returned to Earth,",
    "mi misión personal no había terminado...": "my personal mission was not over...",
    "Usé todo el dinero que había ganado": "I spent all the money I had earned",
    " y después de unos días de recuperación, al fin todo había pasado.": " and after a few days of recovery, it was finally over.",
    "mi mascota": "my pet",
    "© 2026 - TV2D Facultad de Ingeniería Tecnólogo en Informática - Desarrollado por Charliexover": "© 2026 - TV2D Faculty of Engineering, IT Technologist - Developed by Charliexover",
    "Bienvenido a tu primer día en la colonia marciana.": "Welcome to your first day in the Martian colony.",
    "Soy un robot autónomo de mantenimiento (RAM), preparado para ayudarte a completar la construcción de la colonia.": "I am an autonomous maintenance robot (RAM), ready to help you complete the colony.",
    "Entre tus pertenencias ya se encuentran algunas semillas de zanahoria, te recomiendo que las plantes en la granja y las riegues para que crezcan.": "You already have some carrot seeds. I recommend planting them on the farm and watering them so they can grow.",
    "Saliendo de aquí, a mano derecha —bip bop— (izquierda si esto fuera un videojuego terrícola con vista cenital, bip-bop), encontrarás el módulo de plantación. ¡Y RECUERDA!": "As you leave, turn right, beep boop---left if this were a top-down Earth game, beep-bop---you'll find the planting module, and REMEMBER!!!",
    "Tienes un tanque de oxígeno limitado, así que no te alejes demasiado de la colonia.": "You have a limited oxygen supply, so don't stray too far from the colony.",
    "Como acordamos, tu misión es terminar la construcción de la base marciana.": "As agreed, your mission is to complete construction of the Martian base.",
    "Al terminarla, se acreditarán 500 mil dólares en tu cuenta personal.": "Once it is completed, $500,000 will be credited to your personal account.",
    "Seguiremos en contacto para informarte de cualquier novedad.": "We will keep in touch to inform you of any updates.",
}

_TEMPLATES = (
    ("Chatarra: {}", "Scrap: {}"),
    ("Faltan {} dias", "{} days remaining"),
    ("Faltan {} días", "{} days remaining"),
    ("Tiempo de crecimiento: {} días", "Growth Time: {} days"),
    ("Compraste una semilla de {} por {} créditos.", "You bought a {} seed for {} credits."),
    ("Créd. acumulados: {}", "Total Credits: {}"),
    ("Zanahorias: {}", "Carrots: {}"),
    ("Papas: {}", "Potatoes: {}"),
    ("Tomates: {}", "Tomatoes: {}"),
    ("Repollos: {}", "Cabbages: {}"),
    ("Materiales: {}", "Materials: {}"),
    ("Chatarra: {}", "Scrap: {}"),
    ("Guardado {}", "Save {}"),
    ("Tienes {}", "You have {}"),
    ("Vendiste {} malezas por {} créditos.", "You sold {} weeds for {} credits."),
    ("Vender malezas (1 cr. c/u) - Tienes {}","Sell Weeds (1 cr. each) - You have  {}"),
    ("Continuar - Día {} | Créditos: {}", "Continue - Day {} | Credits: {}"),
    ("Continuar - Día {} | Créditos: {}", "Continue - Day {} | Credits: {}"),
    ("No se pudo abrir la partida: {}", "Could not open save: {}"),
    ("No se pudo iniciar la partida: {}", "Could not start game: {}"),
    ("Compraste una semilla de {} por {} créditos.", "You bought a {} seed for {} credits."),
    ("No puedes llevar más de {} semillas de este tipo.", "You can't carry more than {} seeds of this type."),
    ("DÍA {}", "DAY {}"),
    ("Día {}", "Day {}"),
    ("Leer correos ({})", "Read mail ({})"),
    ("Cosechas vendidas por {} créditos.", "Crops sold for {} credits."),
    ("Materiales vendidos por {} créditos.", "Materials sold for {} credits."),
    ("{} - {} cr. (tienes {})", "{} - {} cr. (you have {})"),
    ("< Anterior     Página {}/{}     Siguiente >", "< Previous     Page {}/{}     Next >"),
    ("Página {}/{}", "Page {}/{}"),
    ("E: retirar {} materiales", "E: collect {} materials"),
    ("Procesando: faltan {} días", "Processing: {} days remaining"),
    ("Enviando datos... {}%", "Sending data... {}%"),
    ("Datos pendientes en Antena: {}. Descarga los datos y vuelve a esta PC.", "Antenna data pending: {}. Download the data and return to this computer."),
    ("Datos enviados correctamente. Descarga: {}%.", "Data sent successfully. Download: {}%."),
    ("{}: {}. +{} tierra, +{} atmósfera, +{} minerales.", "{}: {}. +{} soil, +{} atmosphere, +{} minerals."),
    ("{} | {} días | {} créditos", "{} | {} days | {} credits"),
    ("EN MISIÓN: {} ({} días)", "ON MISSION: {} ({} days)"),
    ("TIERRA +{}  |  ATMÓSFERA +{}  |  MINERALES +{}", "SOIL +{}  |  ATMOSPHERE +{}  |  MINERALS +{}"),
    ("¡Recompensas obtenidas: +{} créditos!", "Rewards earned: +{} credits!"),
    (
        "{} / {} muestras    |    Recompensa: {} créditos",
        "{} / {} samples    |    Reward: {} credits"
    ),
    ("Energía: {}%", "Power: {}%"),
    ("El mate te ayudó a conseguir {} créditos.", "The mate helped you earn {} credits."),
    ("Datos de Antena {} descargados.", "Antenna data {} downloaded."),
    ("Línea {} reparada. Energía del generador: {}%.", "Line {} repaired. Generator power: {}%."),
    ("Línea {} ya está reparada.", "Line {} is already repaired."),
    ("Necesitas {} materiales para reparar esta línea.", "You need {} materials to repair this line."),
    ("Lugar de construcción: {}.", "Building site: {}."),
    ("Lugar de construcción: {}.", "Building site: {}."),
    ("E: lugar de construcción de {}", "E: build {}"),
    ("¿Usar {} materiales para reparar Línea {}?", "Use {} materials to repair Line {}?"),
    ("E: interactuar con antena {}", "E: interact with antenna {}"),
    ("E: Línea {} ya reparada", "E: Line {} already repaired"),
    ("E: reintentar reparación de línea {}", "E: retry Line {} repair"),
    ("E: reparar línea {} ({} materiales)", "E: repair Line {} ({} materials)"),
    ("La Antena {} está operando correctamente.{}.", "Antenna {} is operating correctly.{}."),
    ("Antena {}.", "Antenna {}."),
    ("De: {}", "From: {}"),
    ("Página {}/{}", "Page {}/{}"),
    ("{} te está esperando ansioso a que regreses a la Tierra.", "{} is eagerly waiting for you to return to Earth."),
    ("Costo: {} créditos", "Cost: {} credits"),
    ("y {} materiales", "and {} materials"),
    ("Tiempo de crecimiento: {} días", "Growing time: {} days"),
    ("Precio de venta: {} créditos", "Sale price: {} credits"),
    ("Requiere al menos {} estrellas encendidas", "Requires at least {} stars lit"),
    ("{} todavía no está disponible.", "{} is not available yet."),
    ("Necesitas al menos {} estrellas encendidas para comprar {}.", "You need at least {} stars lit to buy {}."),
    ("No tienes suficientes recursos para desbloquear {}.", "You don't have enough resources to unlock {}."),
    ("Primero debes desbloquear {}.", "You must unlock {} first."),
    ("Solo {} y yo", "Just {} and me"),
    ("Día {} avanzado, pero no se pudo guardar: {}", "Day {} advanced, but could not save: {}"),
    ("Bienvenido a Marte, {}", "Welcome to Mars, {}"),
    ("Sobre {}", "About {}"),
    ("El archivo de la partida {} no es válido.", "Save file {} is invalid."),
    ("El archivo de la partida {} no es válido.", "Save file {} is invalid."),
    ("Partida {} guardada.", "Game {} saved."),
    # Correos: cada línea del mensaje tiene su propia traducción.
    ("Buenos días, {}.", "Good morning, {}."),
    ("Le recuerdo que {} necesita un tratamiento urgente.", "This is a reminder that {} urgently needs treatment."),
    ("Su enfermedad está avanzando rápido, pero estimo que aún le quedan algunos meses de vida.", "The illness is progressing quickly, but I estimate they still have a few months to live."),
    ("El tratamiento cuesta alrededor de 500 mil dólares.", "The treatment costs around $500,000."),
    ("Espero noticias al respecto. Saludos cordiales.", "I look forward to hearing from you. Kind regards."),
    ("Bienvenido a tu nueva residencia en Marte, {}.", "Welcome to your new residence on Mars, {}."),
    ("Como acordamos, tu misión es terminar la construcción de la base marciana.", "As agreed, your mission is to complete construction of the Martian base."),
    ("Al terminarla, se acreditarán 500 mil dólares en tu cuenta personal.", "Once it is completed, $500,000 will be credited to your personal account."),
    ("Seguiremos en contacto para informarte de cualquier novedad.", "We will keep you informed of any updates."),
    ("En tu posesión tienes una regadera y semillas.", "You have a watering can and seeds."),
    ("Sal y ve hacia el oeste, donde verás un campo en el que podrás plantarlas.", "Go outside and head west, where you will find a field where you can plant them."),
    ("El oxígeno es limitado, así que se recomienda no merodear demasiado.", "Oxygen is limited, so we recommend not wandering too far."),
    ("Presiona la tecla G para abrir el menú de mejoras.", "Press G to open the upgrades menu."),
    ("Si quieres ver la cantidad de recursos que tienes, presiona Tab.", "Press Tab to check how many resources you have."),
    ("Cada misión que cumplas (construir edificios, reparar generador y acumular 100 mil créditos) agregará estrellas a la interfaz superior derecha.", "Each mission you complete (build, repair generator and accumulate 100,000 credits) will add stars to the interface in the upper-right corner."),
    ("Al conseguir las 5, podrás irte al este, donde te espera un cohete que te llevará a la Tierra.", "Once you have all 5, you can head east, where a rocket will be waiting to take you to Earth."),
    ("Buen trabajo, {}.", "Well done, {}."),
    ("Has completado el centro de datos exitosamente.", "You have successfully completed the Data Center."),
    ("Has completado todas las expediciones.", "You have completed all expeditions."),
    ("Has construido el centro de reciclaje.", "You have built the Recycling Center."),
    ("Has reparado el generador de la base.", "You have repaired the base generator."),
    ("Has conseguido una suma total de 100 mil créditos.", "You have earned a total of 100,000 credits."),
    ("Te has ganado tu estrella del mérito. ¡Sigue así!", "You have earned your merit star. Keep it up!"),
    ("Buenos días o noches; no sé cómo será ahí arriba.", "Good morning or evening; I wonder what it's like up there."),
    ("{} está de buen humor hoy. Pasaron una noticia sobre usted en la tele y creo que eso le levantó el ánimo.", "{} is in a good mood today. They showed a story about you on TV, and I think it cheered them up."),
    ("Saludos cordiales.", "Kind regards."),
    ("El otro día compré un muñeco de astronauta en una tienda y se lo di a {}.", "The other day, I bought an astronaut doll at a store and gave it to {}."),
    ("No se despega del muñeco y lo abraza todo el tiempo.", "They won't let go of the doll and hug it all the time."),
    ("Hola, {}.", "Hello, {}."),
    ("Perdí ese mate en mi primera expedición. No entiendo cómo pudo haber terminado dentro de una cueva.", "I lost that mate on my first expedition. I don't understand how it could have ended up inside a cave."),
    ("Que la agencia no se entere de esto, por favor. ¿Qué te parece un incentivo? Así estarás más cerca de esos 100 mil créditos. Mira tu monitor de recursos :)", "Please don't let the agency find out about this. How about an incentive? That way, you'll be closer to earning those 100,000 credits. Check your resource monitor :)"),
    ("Se ha detectado una tormenta de arena en la zona.", "A sandstorm has been detected in the area."),
    ("Se recomienda no estar mucho tiempo afuera.", "We recommend not staying outside for too long."),
    ("Investigaremos una forma de que pueda protegerse.", "We will look into ways to protect you."),
    ("Por el momento, tenga mucho cuidado.", "In the meantime, please be very careful."),
    ("Tiene a su disposición un nuevo traje antitormentas.", "A new storm-resistant suit is now available to you."),
    ("Abra el menú de mejoras y desbloquee el traje.", "Open the upgrades menu and unlock the suit."),
    ("Esperemos que le sea útil.", "We hope you find it useful."),
    ("Debido a cambios internos en la organización le pedimos", "Due to internal changes within the organization, we ask you to"),
    ("que vuelva a ingresar su número de cuenta y clave en el sistema.", "re-enter your account number and password into the system."),
    ("Continue en el siguiente enlace.", "Continue at the following link."),
    ("Le pedimos disculpas por las molestias ocasionadas", "We apologize for the inconvenience."),
    ("Ya ha pasado un mes desde su llegada a la colonia.", "It has been a month since your arrival at the colony."),
    ("El equipo de la agencia le felicita por su desempeño y le recuerda que aún queda mucho por hacer.", "The agency team congratulates you on your performance and reminds you that there is still much to be done."),
)

_COMPILED_TEMPLATES = tuple(
    (
        re.compile(
            "^" + re.escape(" ".join(source.split())).replace(
                r"\{\}", "(.*?)"
            ) + "$"
        ),
        target,
    )
    for source, target in _TEMPLATES
)


def get_language():
    return _language


def set_language(language):
    global _language
    if language not in (LANGUAGE_SPANISH, LANGUAGE_ENGLISH):
        raise ValueError(f"Unsupported language: {language}")
    _language = language


def toggle_language():
    set_language(
        LANGUAGE_ENGLISH
        if _language == LANGUAGE_SPANISH
        else LANGUAGE_SPANISH
    )


def _normalizar_clave(texto):
    """Ignora saltos de línea y espacios repetidos al comparar traducciones."""
    return " ".join(texto.split())

_TRANSLATIONS_NORMALIZED = {
    _normalizar_clave(original): traduccion
    for original, traduccion in _TRANSLATIONS.items()
}

def translate(text):
    if not isinstance(text, str):
        return text

    return _translate_cached(text, _language)


@lru_cache(maxsize=8192)
def _translate_cached(text, language):
    if language == LANGUAGE_SPANISH:
        return text

    stripped = text.strip()

    leading_whitespace = text[: len(text) - len(text.lstrip())]
    trailing_whitespace = text[len(text.rstrip()) :]

    clave_normalizada = _normalizar_clave(stripped)

    # 1. Búsqueda directa: O(1).
    traduccion = _TRANSLATIONS_NORMALIZED.get(clave_normalizada)

    if traduccion is not None:
        return f"{leading_whitespace}{traduccion}{trailing_whitespace}"

    # 2. Comprobar plantillas dinámicas.
    for pattern, template in _COMPILED_TEMPLATES:
        match = pattern.match(clave_normalizada)

        if match:
            translated = template.format(
                *(
                    _translate_cached(value, language)
                    for value in match.groups()
                )
            )

            return f"{leading_whitespace}{translated}{trailing_whitespace}"

    # 3. Traducir individualmente las líneas.
    if "\n" in stripped:
        translated = "\n".join(
            _translate_cached(line, language)
            for line in stripped.split("\n")
        )

        return f"{leading_whitespace}{translated}{trailing_whitespace}"

    return text


class LocalizedFont:
    def __init__(self, *args, **kwargs):
        self._font_args = args
        self._font_kwargs = kwargs
        self._font = pygame.font.Font(*args, **kwargs)
        self._fuentes_escaladas = {}

    def render(self, text, *args, **kwargs):
        return self._font.render(translate(text), *args, **kwargs)

    def render_scaled(self, text, escala, *args, **kwargs):
        tamano_original = self._font_args[1]
        tamano_escalado = max(1, round(tamano_original * escala))

        if tamano_escalado not in self._fuentes_escaladas:
            argumentos = list(self._font_args)
            argumentos[1] = tamano_escalado

            self._fuentes_escaladas[tamano_escalado] = pygame.font.Font(
                *argumentos,
                **self._font_kwargs,
            )

        fuente = self._fuentes_escaladas[tamano_escalado]

        return fuente.render(translate(text), *args, **kwargs)

    def __getattr__(self, name):
        return getattr(self._font, name)