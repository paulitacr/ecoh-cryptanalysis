import sympy
import secrets


#Algoritme 2.143 de la bibliografia Handbook of Applied Cryptography
#Càlcul de a^k dins Z_p
def square_and_multiply(a:int, k: int, p: int) -> int:

    b = 1
    #Si l'exponent és 0, aleshores a^0 = 1 i s'ha acabat
    if k == 0:
        return b

    A = a
    # processa el bit menys significatiu
    if k & 1:  # si k_0 = 1
        b = a

    k >>= 1  # passem al següent bit
    while k > 0:
        #A <- A^2 mod p
        A = (A * A) % p
        #Si el bit actual és 1, b <- A * b mod p
        if k & 1:
            b = (A * b) % p
        k >>= 1
    return b

#Retorna les dues arrels quadrades de 'a' mod p, quan p és un primer tal que p ≡ 3 (mod 4) o p≡5 (mod 8).
def sqrt_mod_p(p: int, a:int):

    if p % 4 == 3:
        exp=(p+1)//4
        r=square_and_multiply(a,exp,p)
        return r,(-r) % p

    if p % 8 == 5:

        #Calculam d = a^{(p-1)/4} mod p emprant algoritme 2.143
        exp=(p-1)//4
        d=square_and_multiply(a,exp,p)
        if d==1:
            exp2=(p+3)//8
            r=square_and_multiply(a,exp2,p)
        if d==p-1:
            exp3=(p-5)//8
            four_a=(4*a)%p
            four_a_with_exp3=square_and_multiply(four_a,exp3,p)
            r=four_a_with_exp3*2*a % p

        #Calcula r = a^{(p+1)/4} mod p emprant algoritme 2.143
        exponent = (p + 1) // 4
        r = square_and_multiply(a, exponent, p)

        #Retorna (r, -r mod p)
        return r, (-r) % p

    raise ValueError("Cas no suportat per al càlcul d'arrels quadrades")

# Funció on, donat un punt P qualsevol, comprovam si és generador de la nostra corba el·líptica.
# Per això comprovam que el punt no és la identitat i que cap dels divisors primers de m+1
# multiplicat pel punt ens dona la identitat
def is_generator(P, m,identity,prime_divisors) -> bool:
    if P == identity: #si és la identitat, no és generador
        return False
    for q in prime_divisors:
        n = (m+1) // q
        if (n*P) == identity:
            return False
    return True


def find_generator(E,m, identity,max_attempts: int = 1000):
    # Volem trobar el generador de la corba el·líptica, és a dir, un punt d'ella tal que el seu ordre sigui m+1
    N=m+1
    prime_divisors = list(sympy.factorint(N).keys())
    for i in range(max_attempts):
        P = random_point(E,m) # Recorda generar punts aleatoris escollint x, després calculant x^3 + 1, després cercant solucions de y^2 = x^3+1.
        if is_generator(P, m,identity,prime_divisors):
            return P
    raise Exception(f"Generator of E not found after {max_attempts} attempts.")


def random_point(E,m):

    while True:
        x=secrets.randbelow(m)
        x3=square_and_multiply(x,3, m)
        r=(x3+1)%m

        # r és residu quadràtic?
        if r==0:
            return x,0
        else:
            exp=(m-1)//2
            a=square_and_multiply(r,exp,m)

            if a==1: # Si a=1, r és residu quadràtic i podem fer l'arrel
                y1,y2=sqrt_mod_p(m,r)
                bit_aleatori=secrets.randbits(1)
                if bit_aleatori==0:
                    return E.Point(E,x,y1)
                else:
                    return E.Point(E,x,y2)



#Test probabilístic de Miller-Rabin de la bibliografia Handbook of Applied Cryptography
#Retorna True si és un primer probable i False en cas de ser un compost
#Probabilitat de que declari un nombre compost com a primer és 4^{-t}.
def miller_rabin_test(n:int,t:int=16):
    if n<2 or (n%2)==0:
        return False
    if n in (2,3):
        return True
    if t<1:
        raise ValueError("Per a poder aplicar aquest test, el paràmetre de seguretat t ha de ser major a 1")

    # n - 1 = 2^s *r amb r imparell perquè n-1 és parell
    r = n - 1
    s=0
    while r%2==0:
        r = r//2
        s=s+1

    #Repetir el test t vegades
    for _ in range(t):
        #Triam un nombre aleatori a tal que 2<=a<=n-2
        a=secrets.randbelow(n-3)+2

        #Calculam y=a^r mod n emprant Algoritm 2.143
        y=square_and_multiply(a,r,n)

        # Comprovar que y !=1 i y!=n-1
        if y!=1 and y!=n-1:
            j=1
            while j<=s-1 and y!=n-1:
                #Elevam al quadrat mòdul n
                y=square_and_multiply(y,2,n)

                if y==1:
                    return False #Es nombre compost
                j=j+1

            if y!=n-1:
                return False
    return True


def choose_m(n:int):
    #Hem d'elegir un m tal que:
    # 1. Nombres primers
    # 2. És 11 mòdul 12 (això recordem que és perquè així serà 3 mod 4 per al càlcul fàcil d'arrels quadrades
    # i, a més, serà 2 mòdul 3 per tal de que f(x) = x^3 sigui un automorfirsme i la CE y^2=x^3+1 tengui p+1 elements)
    # 3. m>2^n
    while True:
        m=secrets.randbits(n+1) #Nombre amb n+1 bits
        m |=(1<<n) #Forçar primer bit
        m |= 1 #Forçar que sigui imparell --> Els parells no són mai primers

        #Miram si m = 11 mòd 12 i, en cas de no ser-ho, sumam el mínim enter dins [0,11] tal que el resultat
        # si que sigui 11 mòd 12
        m += (11 - m) % 12

        if miller_rabin_test(m,t=16):
            return m

