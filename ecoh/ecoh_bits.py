import utils_for_ecoh

#IMPLEMENTACIÓ ECOH EN BITS

#FASE 1: EMPLENAMENT versió amb bits
#Donat un missatge M, emplenam amb un 1 i tants de 0 fins que sigui múltiple de blen. En cas de que ja ho sigui, també es farà


def pad_message(data:int, data_len:int, blen: int):

    #Afegim el bit 1
    data_with_1 = (data << 1) | 1
    data_len=data_len+1

    #Ara necessitam saber quants bits 0 hem de afegir per a que sigui múltiple de blen
    remainder=data_len%blen

    if remainder !=0:
        num_zeros=blen-remainder

        #Afegim el nombre de zeros que volem i li canviam el nom
        data=(data_with_1<<num_zeros)
        data_len=data_len+num_zeros

    return data, data_len


#FASE 2: SEGMENTACIÓ
#En aquesta fase, hem de dividir el missatge rellenat obtengut en la fase 1 en blocs de blen bits

def split_into_blocks(padded_message,padded_message_len,blen):
    number_blocks=padded_message_len//blen
    mask=(1<<blen)-1

    #Cream una llista buida on anirem introduint cada bloc
    Nblocks=[]
    for i in range (number_blocks):
        shift=(number_blocks-1-i)*blen
        block_Ni=(padded_message>>shift)&mask
        Nblocks.append(block_Ni)

    #Retornam els blocs obtenguts
    return Nblocks

#FASE 3: INDEXACIÓ
#En aquesta fase, es pretén construir els O_i's de manera següent O_i=N_i|I_i on I_i representa l'índex i en ilen bits

def index_blocks(blocks: list[int], ilen):

    indexed_blocks: list[int] = [] #llista buida on anirem introduint els O_i's

    for i, Ni in enumerate(blocks):

        #Comprovam que i hi cap en ilen bits
        if i>=(1<<ilen):
            raise ValueError(f"L'índex {i} no hi cap en {ilen} bits")

        Ii = i #representar i en ilen bits
        Oi = (Ni<<ilen) | Ii #Crear els O_i's sumant
        indexed_blocks.append(Oi)

    return indexed_blocks

#FASE 4: CHECKSUM
#Donats els N_i's amb i=1,...,k-1, feim el seu checksum i després indexam dit bloc.

def checksum_block(N_blocks: list[int],blen:int,data_len:int, ilen:int):

    #XOR dels N_i
    xor_Ni = N_blocks[0]
    for b in N_blocks[1:]:
        xor_Ni ^=b

    data_len=data_len//blen

    if data_len <0 or data_len >= (1 << ilen):
        raise ValueError(f"k={data_len} no hi cap en {ilen} bits")

    #concatenació del checksum amb l'indexació
    Ok=(xor_Ni<<ilen)|data_len

    return Ok

#FASE 5: Construcció en coordenades x_i.

def build_x(Oi,m,clen, curve):

    #Posam clen bits darrera --> és el mateix que multiplicar per 2^clen
    #Els bits a davant són implícits i no afecten en res
    Oi_block_right=Oi << clen

    #Anem a trobar el menor c tal que sumat a x ens dona un valor de <G>
    finded_c=False
    c=0
    while finded_c==False:
        Xi=Oi_block_right+c
        x_int=Xi % m
        x3 = utils_for_ecoh.square_and_multiply(x_int, 3, m) #Calculam x^3
        r = (x3 + 1) % m #Calculam x^3+1

        #Definim x com a component x d'un punt de la nostra corba
        x=curve.field.from_coefficients(x_int)

        exp = (m - 1) // 2
        a = utils_for_ecoh.square_and_multiply(r, exp, m)
        if a == 1:  # Si a=1, r és residu quadràtic i podem fer l'arrel
            return x
        c=c+1

#FASE 6: Determinació del punt P_i

#Donada la component x de la fase anterior, obtenim els dos possibles valors y^2=x^3+1
#per a posteriorment elegir quin satisfà la condició que volem i quedar-nos únicament amb ell
def find_points_given_x_coordinate(curve,x,p,Ni,blen):

    x_num=x.coefficients[0]
    #Definim les dues y possibles
    y_squared=(x_num**3+1)% p
    y_pos,y_neg= utils_for_ecoh.sqrt_mod_p(p, y_squared)
    y_pos=curve.field.from_coefficients(y_pos)
    y_neg=curve.field.from_coefficients(y_neg % p)

    #Definim els dos punts
    P1=curve.point(x,y_pos)
    P2=curve.point(x,y_neg)

    # Agafam el bit de més a l'esquerre de Ni
    left_bit = (Ni >> (blen - 1)) & 1

    # Calculam l'invers de la nostra x --> x^{-1} congruent amb x^{p-2}
    inv=pow(x_num,p-2,p)

    #Calculam producte y * inv(x) mòd p per a ambdós casos
    div1=(y_pos.coefficients[0]*inv)%p

    #Agafam el bit menys significatiu de la primera divisió
    bit1=div1&1

    #Revisam quin dels dos és el que volem perquè coincideix amb la variable left_bit
    if bit1 ==left_bit:
        return P1
    else:
        return P2
#FASE 7: Suma dels punts
def sum_points(points):

    Q=points[0] #començam agafant el primer element

    #Sumam la resta d'elements
    for Pi in points[1:]:
        Q=Q+Pi

    return Q


#FASE 8: Càlcul de la sortida
def calculate_output(Q, G, n):
    if Q.x is None:
        print("Q és el punt a l'infinit i, per tant, la sortida és indefinida")
        return None

    xQ=int(Q.x.coefficients[0]) #ens quedam amb la x si no és el punt a l'infinit
    t=xQ//2 #divisió entera
    R=Q+t*G #calculam el nou punt R

    if R.x is None:
        print("R és el punt a l'infinit i, per tant, la sortida és indefinida")
        return None

    xR=int(R.x.coefficients[0]) #ens quedam amb la x si no és el punt a l'infinit
    H=xR % (2**n)

    return H