import math
import secrets

import utils_for_ecoh
import fields.primeorder
from curves.curves import WeierstrassCurve
import ecoh_algorithm

import os
from datetime import datetime
import time

## ATAC GENÈRIC D'ANIVERSARI
## 2^{n/2} intents per trobar una col·lisió
def generic_birthday_attack(n,mlen,blen,clen,ilen,m,E,identity,generator,max_trials):
    start_time = time.perf_counter()
    dictionary={} #diccionari buit per anar guardant
    for t in range(1,max_trials+1):
        M = secrets.randbits(mlen)
        resum = ecoh_algorithm.ecoh_algorithm(M, mlen, n, blen, clen, ilen, m, E, identity, generator)

        if resum in dictionary:
            M_prev, resum_prev=dictionary[resum]
            if M_prev != M:
                time_attack = time.perf_counter() - start_time
                table_size = len(dictionary)
                return M,resum,M_prev,resum_prev,t,time_attack,table_size
        else:
            dictionary[resum]=(M,resum)
    time_attack = time.perf_counter() - start_time
    table_size = len(dictionary)
    return None, None,None,None,max_trials,time_attack,table_size

#ATAC D'ANIVERSARI BASAT EN ECOH
def birthday_attack(blen,clen,ilen,m,E,identity, k):

    start_time=time.perf_counter()

    mlen=6*blen #definim mida dels missatges
    M_target=secrets.randbits(mlen) #definim el missatge objectiu
    Q= ecoh_algorithm.compute_Q(M_target,mlen,blen,clen,ilen,m,E,identity)

    #Calculam X1 i X2 per l'atac
    X1,X2=ecoh_algorithm.compute_X1_X2_for_attack(mlen,blen,clen,ilen,m,E,identity)

    #Càlcul de T: T=Q-X1-X2, que es manté constant durant l'atac
    T = Q+(-X1)+(-X2)

    #Taules per emmagatzemar els valors A, que és la suma dels punts dels 3 primers blocs, i B, que és la suma dels
    # punts dels 3 darrers blocs
    tableA={}
    tableB={}

    for i in range(k):

        #GENERACIÓ D'UN NOU VALOR D'A
        #M0 i M1 aleatoris
        M0=secrets.randbits(blen)
        M1=secrets.randbits(blen)

        #Construïm M2
        M2 = M0 ^ M1

        #Sumam els punts obtinguts dels blocs anteriors
        A=(ecoh_algorithm.point_of_block(M0,0,blen, ilen, clen, m, E, identity)+
           ecoh_algorithm.point_of_block(M1,1,blen,ilen, clen, m, E, identity)+
           ecoh_algorithm.point_of_block(M2,2,blen,ilen,clen,m,E,identity))

        #Càlcul de la clau
        if A==identity:
            keyA=("INF","INF")
        else:
            keyA=(A.x,A.y)

        #Comprovar si existeix a la taula B
        if keyA in tableB:
            M3, M4 = tableB[keyA]
            M5 = M3 ^ M4

            #Construïm missatge
            M_collisioned=0
            for block in (M0,M1,M2,M3,M4,M5):
                M_collisioned=(M_collisioned << blen) | block

            #Comprovam que els dos missatges siguin diferents
            if M_collisioned != M_target:
                time_attack=time.perf_counter()-start_time
                len_tableA=len(tableA)
                len_tableB=len(tableB)
                total_table_size=len_tableA+len_tableB
                return M_target, Q, M_collisioned,i+1, time_attack,len_tableA,len_tableB,total_table_size

        #Si no hi ha coincidència, la ficam a tableA
        tableA[keyA] = (M0, M1)

        # GENERACIÓ D'UN NOU VALOR DE B
        # M3 i M4 aleatoris
        M3 = secrets.randbits(blen)
        M4 = secrets.randbits(blen)

        # Construïm M5
        M5 = M3 ^ M4

        # Sumam els punts obtinguts dels blocs anteriors
        S = (ecoh_algorithm.point_of_block(M3, 3, blen, ilen, clen, m, E, identity) +
             ecoh_algorithm.point_of_block(M4, 4, blen, ilen, clen, m, E, identity) +
             ecoh_algorithm.point_of_block(M5, 5, blen, ilen, clen, m, E, identity))

        # Valors de la taula B
        B = T + (-S)

        # Càlcul de la clau
        if B == identity:
            keyB = ("INF", "INF")
        else:
            keyB = (B.x, B.y)

        # Comprovar si existeix a la taula A
        if keyB in tableA:
            M0, M1 = tableA[keyB]
            M2 = M0 ^ M1

            # Construïm missatge
            M_collisioned = 0
            for block in (M0, M1, M2, M3, M4, M5):
                M_collisioned = (M_collisioned << blen) | block

            # Comprovam que els dos missatges siguin diferents
            if M_collisioned != M_target:
                time_attack = time.perf_counter() - start_time
                len_tableA = len(tableA)
                len_tableB = len(tableB)
                total_table_size = len_tableA + len_tableB
                return M_target, Q, M_collisioned, i + 1, time_attack, len_tableA, len_tableB, total_table_size

        # Si no hi ha coincidència, la ficam a tableB
        tableB[keyB] = (M3, M4)

    time_attack = time.perf_counter() - start_time
    len_tableA = len(tableA)
    len_tableB = len(tableB)
    total_table_size = len_tableA + len_tableB

    return None,None,None,k,time_attack,len_tableA,len_tableB,total_table_size



def main():
    print("ALGORITME ECOH")
    # Definim el valor de n i l'aniré modificant per codi a mesura que faci proves.
    # Sempre agafaré un valor múltiple de 4 per a poder definir els paràmetres blen,ilen, clen sense problema
    n=32

    # Calculam els paràmetres que depenen de n.
    blen = n // 2
    ilen = n // 4
    clen = n // 4
    mlen=6*blen

    # Elecció del paràmetre m.
    # S'ha de tenir en compte que m>=blen+clen+ilen. Ara bé, m>=2^n>n=blen+clen+ilen
    m= utils_for_ecoh.choose_m(n)
    assert m >= blen + clen + ilen

    # Una vegada elegit el paràmetre m, definim F_m={0,1,2,...,m-1} (cos finit d'ordre m)
    Fm=fields.primeorder.FiniteFieldPrimeOrder(m)

    # Definim la corba elíptica y^2=x^3+1
    E = WeierstrassCurve(a=0,b=1,field=Fm)

    # Definim la identitat del grup
    identity=E.Point(E,None,None)

    #ATAC D'ANIVERSARI GENÈRIC ----------------------------------------------------------------------------------------

    # Calcular generador
    generador = utils_for_ecoh.find_generator(E, m, identity)

    # Intents per a trobar una col·lisió cada vegada
    iterations_expected = 1 << (n // 2)
    max_trials = 10 * iterations_expected

    # Crear carpeta per guardar els resultats
    results_folder = "resultats_birthday_attack_generic"
    os.makedirs(results_folder, exist_ok=True)

    # Crear nom únic de fitxer amb data i hora
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    log_filename = f"birthday_attack_n{n}_{timestamp}.txt"
    details_filename = f"birthday_details_n{n}_{timestamp}.txt"

    log_path = os.path.join(results_folder, log_filename)
    details_path = os.path.join(results_folder, details_filename)

    # Llistes per guardar resultats experimentals
    iterations_results = []
    time_results = []
    table_size_results = []

    num_collisions=0
    num_experiments = 100

    with open(log_path, "w", encoding="utf-8") as log_file, \
            open(details_path, "w", encoding="utf-8") as details_file:

        # Capçalera del log
        log_file.write("ATAC D'ANIVERSARI GENÈRIC\n")
        log_file.write(f"n = {n}\n")
        log_file.write(f"blen = {blen}, ilen = {ilen}, clen = {clen}\n")
        log_file.write(f"mlen = {mlen}\n")
        log_file.write(f"m = {m}\n")
        log_file.write(f"Intents esperats = {iterations_expected}\n")
        log_file.write(f"k = {max_trials}\n")
        log_file.write(f"Nombre d'experiments = {num_experiments}\n\n")

        # Capçalera del fitxer de resultats detallats
        details_file.write("experiment\tcollision_found\titerations\ttime_attack\ttable_size\n")

        #Experiments
        for i in range(num_experiments):
            print(f"Començant execució {i + 1}...")
            log_file.write(f"Començant execució {i + 1}...\n")

            #Cerca de la col·lisió
            M, resum, M_prev, resum_prev, iterations, time_attack, table_size = generic_birthday_attack(n, mlen, blen, clen, ilen, m, E, identity, generador, max_trials)
            collision_found=M is not None

            if collision_found:
                if resum == resum_prev:
                    num_collisions += 1

                    # Guardam resultats només de les execucions amb col·lisió vàlida
                    iterations_results.append(iterations)
                    time_results.append(time_attack)
                    table_size_results.append(table_size)

                    print(f"Execució {i + 1}: col·lisió trobada després de {iterations} iteracions")
                    log_file.write(f"Execució {i + 1}: col·lisió trobada després de {iterations} iteracions\n")
                else:
                    print(f"Execució {i + 1}: s'ha retornat un candidat però no és una col·lisió vàlida")
                    log_file.write(f"Execució {i + 1}: s'ha retornat un candidat però no és una col·lisió vàlida\n")
                    collision_found = False
            else:
                print(f"L'execució {i + 1} no ha trobat cap col·lisió")
                log_file.write(f"L'execució {i + 1} no ha trobat cap col·lisió\n")

            details_file.write(f"{i + 1}\t{collision_found}\t{iterations}\t{time_attack}\t{table_size}\n")


        # Anàlisi de rendiment
        log_file.write("\nRESULTATS FINALS\n")

        success_rate=num_collisions/num_experiments

        if iterations_results:
            # Iteracions
            minim_iterations = min(iterations_results)
            maxim_iterations = max(iterations_results)
            mitjana_iterations = sum(iterations_results) / len(iterations_results)

            # Temps
            minim_time = min(time_results)
            maxim_time = max(time_results)
            mitjana_time = sum(time_results) / len(time_results)

            # Mida de la taula
            minim_table_size = min(table_size_results)
            maxim_table_size = max(table_size_results)
            mitjana_table_size = sum(table_size_results) / len(table_size_results)

            # Mostram per pantalla
            print("Nombre d'experiments totals:", num_experiments)
            print("Nombre de col·lisions trobades:", num_collisions)
            print("Execucions sense col·lisió vàlida:", num_experiments - num_collisions)
            print("Percentatge d'èxit:", success_rate)

            print("Mínim iteracions:", minim_iterations)
            print("Màxim iteracions:", maxim_iterations)
            print("Mitjana iteracions:", mitjana_iterations)
            print("Iteracions esperades:", iterations_expected)

            print("Mínim temps:", minim_time)
            print("Màxim temps:", maxim_time)
            print("Mitjana temps:", mitjana_time)

            print("Mínima mida de la taula:", minim_table_size)
            print("Màxima mida de la taula:", maxim_table_size)
            print("Mitjana mida de la taula:", mitjana_table_size)

            # Guardam al fitxer
            log_file.write(f"Nombre d'experiments totals: {num_experiments}\n")
            log_file.write(f"Nombre de col·lisions trobades: {num_collisions}\n")
            log_file.write(f"Execucions sense col·lisió vàlida: {num_experiments - num_collisions}\n")
            log_file.write(f"Percentatge d'èxit: {success_rate}\n")

            log_file.write(f"Mínim iteracions: {minim_iterations}\n")
            log_file.write(f"Màxim iteracions: {maxim_iterations}\n")
            log_file.write(f"Mitjana iteracions: {mitjana_iterations}\n")
            log_file.write(f"Iteracions esperades: {iterations_expected}\n")

            log_file.write(f"Mínim temps: {minim_time}\n")
            log_file.write(f"Màxim temps: {maxim_time}\n")
            log_file.write(f"Mitjana temps: {mitjana_time}\n")

            log_file.write(f"Mínima mida de la taula: {minim_table_size}\n")
            log_file.write(f"Màxima mida de la taula: {maxim_table_size}\n")
            log_file.write(f"Mitjana mida de la taula: {mitjana_table_size}\n")

        else:
            print("No s'ha trobat cap col·lisió vàlida en cap execució.")
            log_file.write("No s'ha trobat cap col·lisió vàlida en cap execució.\n")


    '''
    #ATAC D'ANIVERSARI BASAT EN ECOH-----------------------------------------------------------------------------------
    #Intents per a trobar una col·lisió cada vegada
    iterations_expected = 1 << (n // 2)
    max_trials = 10 * iterations_expected

    # Crear carpeta per guardar els resultats
    results_folder = "resultats_birthday_attack_ecoh"
    os.makedirs(results_folder, exist_ok=True)

    # Crear nom únic de fitxer amb data i hora
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    log_filename = f"birthday_attack_n{n}_{timestamp}.txt"
    details_filename = f"birthday_details_n{n}_{timestamp}.txt"

    log_path = os.path.join(results_folder, log_filename)
    details_path = os.path.join(results_folder, details_filename)

    # Llistes per guardar resultats experimentals
    iterations_results = []
    time_results = []
    lenA_results = []
    lenB_results = []
    total_size_results = []

    num_collisions=0
    num_experiments=1000

    with open(log_path, "w", encoding="utf-8") as log_file, \
            open(details_path, "w", encoding="utf-8") as details_file:

        # Capçalera del log
        log_file.write("ATAC D'ANIVERSARI BASAT EN ECOH\n")
        log_file.write(f"n = {n}\n")
        log_file.write(f"blen = {blen}, ilen = {ilen}, clen = {clen}\n")
        log_file.write(f"mlen = {mlen}\n")
        log_file.write(f"m = {m}\n")
        log_file.write(f"Iteracions esperades = {iterations_expected}\n")
        log_file.write(f"Iteracions màximes = {max_trials}\n")
        log_file.write(f"Nombre d'experiments = {num_experiments}\n\n")

        # Capçalera del fitxer de resultats detallats
        details_file.write("experiment\tcollision_found\titerations\ttime_attack\tlen_tableA\tlen_tableB\ttotal_table_size\n")

        #Experiments
        for i in range(num_experiments):
            print(f"Començant execució {i + 1}...")
            log_file.write(f"Començant execució {i + 1}...\n")

            #Cerca de la col·lisió
            M_target,Q,M_collisioned,iterations,time_attack,len_tableA,len_tableB,total_table_size = birthday_attack(blen, clen, ilen, m, E, identity, max_trials)

            collision_found=M_target is not None

            if collision_found:
                #Calcular la Q dels dos missatges
                Q_target = ecoh_algorithm.compute_Q(M_target, mlen, blen, clen, ilen, m, E, identity)
                Q_coll = ecoh_algorithm.compute_Q(M_collisioned, mlen, blen, clen, ilen, m, E, identity)

                if Q_target == Q_coll:
                    num_collisions += 1

                    # Guardam resultats només de les execucions amb col·lisió vàlida
                    iterations_results.append(iterations)
                    time_results.append(time_attack)
                    lenA_results.append(len_tableA)
                    lenB_results.append(len_tableB)
                    total_size_results.append(total_table_size)

                    print(f"Execució {i + 1}: col·lisió trobada després de {iterations} iteracions")
                    log_file.write(f"Execució {i + 1}: col·lisió trobada després de {iterations} iteracions\n")
                else:
                    print(f"Execució {i + 1}: s'ha retornat un candidat però no és una col·lisió vàlida")
                    log_file.write(f"Execució {i + 1}: s'ha retornat un candidat però no és una col·lisió vàlida\n")
                    collision_found = False
            else:
                print(f"L'execució {i + 1} no ha trobat cap col·lisió")
                log_file.write(f"L'execució {i + 1} no ha trobat cap col·lisió\n")

            # Guardam al fitxer detallat
            details_file.write(
                f"{i + 1}\t{collision_found}\t{iterations}\t{time_attack}\t{len_tableA}\t{len_tableB}\t{total_table_size}\n"
            )


        # Anàlisi de rendiment
        log_file.write("\nRESULTATS FINALS\n")
        if iterations_results:
            # Iteracions
            minim_iterations = min(iterations_results)
            maxim_iterations = max(iterations_results)
            mitjana_iterations=sum(iterations_results)/len(iterations_results)

            # Temps
            minim_time = min(time_results)
            maxim_time = max(time_results)
            mitjana_time = sum(time_results) / len(time_results)

            # Estadístics per tableA
            minim_lenA = min(lenA_results)
            maxim_lenA = max(lenA_results)
            mitjana_lenA = sum(lenA_results) / len(lenA_results)

            # Estadístics per tableB
            minim_lenB = min(lenB_results)
            maxim_lenB = max(lenB_results)
            mitjana_lenB = sum(lenB_results) / len(lenB_results)

            # Mida total
            minim_total_size = min(total_size_results)
            maxim_total_size = max(total_size_results)
            mitjana_total_size = sum(total_size_results) / len(total_size_results)

            # Mostram per pantalla
            print("Nombre d'experiments totals:", num_experiments)
            print("Nombre de col·lisions trobades:", num_collisions)
            print("Execucions sense col·lisió vàlida:", num_experiments - num_collisions)
            print("Percentatge d'èxit:", num_collisions / num_experiments)

            print("Mínim iteracions:", minim_iterations)
            print("Màxim iteracions:", maxim_iterations)
            print("Mitjana iteracions:", mitjana_iterations)
            print("Iteracions esperades:", iterations_expected)

            print("Mínim temps:", minim_time)
            print("Màxim temps:", maxim_time)
            print("Mitjana temps:", mitjana_time)

            print("Mida taula A:")
            print("  mínim:", minim_lenA)
            print("  màxim:", maxim_lenA)
            print("  mitjana:", mitjana_lenA)

            print("Mida taula B:")
            print("  mínim:", minim_lenB)
            print("  màxim:", maxim_lenB)
            print("  mitjana:", mitjana_lenB)

            print("Mínima mida total de les taules:", minim_total_size)
            print("Màxima mida total de les taules:", maxim_total_size)
            print("Mitjana mida total de les taules:", mitjana_total_size)

            # Guardam al fitxer
            log_file.write(f"Nombre d'experiments totals: {num_experiments}\n")
            log_file.write(f"Nombre de col·lisions trobades: {num_collisions}\n")
            log_file.write(f"Execucions sense col·lisió vàlida: {num_experiments - num_collisions}\n")
            log_file.write(f"Percentatge d'èxit: {num_collisions / num_experiments}\n")

            log_file.write(f"Mínim iteracions: {minim_iterations}\n")
            log_file.write(f"Màxim iteracions: {maxim_iterations}\n")
            log_file.write(f"Mitjana iteracions: {mitjana_iterations}\n")
            log_file.write(f"Iteracions esperades: {iterations_expected}\n")

            log_file.write(f"Mínim temps: {minim_time}\n")
            log_file.write(f"Màxim temps: {maxim_time}\n")
            log_file.write(f"Mitjana temps: {mitjana_time}\n")

            log_file.write(f"\nMida taula A:\n")
            log_file.write(f"Mínim: {minim_lenA}\n")
            log_file.write(f"Màxim: {maxim_lenA}\n")
            log_file.write(f"Mitjana: {mitjana_lenA}\n")

            log_file.write(f"\nMida taula B:\n")
            log_file.write(f"Mínim: {minim_lenB}\n")
            log_file.write(f"Màxim: {maxim_lenB}\n")
            log_file.write(f"Mitjana: {mitjana_lenB}\n")

            log_file.write(f"Mínima mida total de les taules: {minim_total_size}\n")
            log_file.write(f"Màxima mida total de les taules: {maxim_total_size}\n")
            log_file.write(f"Mitjana mida total de les taules: {mitjana_total_size}\n")

        else:
            print("No s'ha trobat cap col·lisió vàlida en cap execució.")
            log_file.write("No s'ha trobat cap col·lisió vàlida en cap execució.\n")
    '''

if __name__ == '__main__':
    main()