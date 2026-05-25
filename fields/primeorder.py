#CODI PEDRO BIBILONI + COMENTAT PER PAULA

from fields.base import BaseFiniteField, FieldElement
from fields.utils import bezout_identity_Z

#Implementam una subclasse de grup: F_p (grup d'ordre primer p)

#Al ser una subclasse de BaseFiniteField, hereda totes les seves operacions. Per tant quan creem una subclasse d'aquest tipus
#inicialitzam la subclasse i la classe
class FiniteFieldPrimeOrder(BaseFiniteField):

    def __init__(self, prime):
        super().__init__() #fa una crida a la classe mare per a poder precomputar totes les seves arrels quadrades del grup.
        self.prime = prime #Desa el nombre primer p que defineix F_p per tal de poder fer les operacions posteriorment.


    #Ha de cumplir el que s'ha definit a from_coefficients() de la classe mare. Cada grup decideix com es creen els seus elements
    #a partir d'una llista de coeficients.
    def from_coefficients(self, *coefficients):
        #Primer comprovam que només s'ha passat un element. En cas contrari, es llença l'error "Only one value...". Això és
        #degut a que tot element és només un nombre mòdul p
        assert len(coefficients) == 1, 'Only one value can be converted to a field element.'
        #Agafam el primer i únic valor que s'ha proporcionat per simplificar codi
        value = coefficients[0]

        #Aquí miram el cas especial en que el valor proporcionat ja sigui un elment del grup i no un enter --> el retorna igual
        if isinstance(value, FieldElement) and value.field == self:
            return value

        #Si és un element del grup, però no pertany a aquest en concret, retornam error
        elif isinstance(value, FieldElement):
            raise ValueError(f'Original field ({value.field}) do not match this field ({self})')

        #crea un elemnt que viu en el grup self i que val value mod p
        return FieldElement(self, value)

    #Aquesta funció genera tots els elements possibles del grup F_p
    #Dins la classe mare, havia quedat no implementat, aleshores és necessari implementar-ho aquí per a veure-ho
    #self.prime és l'element p de F_p, aleshores retornam tots els elements {0,1,...p-1}
    #Per a cada element, es crea un objecte FieldElement on guardam el coeficient i el grup al qual pertany
    def field_elements(self):
        return [FieldElement(self, i) for i in range(self.prime)]

    #Donat el grup self (F_p), sumam els dos elements i feim mòdul p. Construeix un nou element FieldElement amb el from_coefficients()
    def addition(self, element_A, element_B):
        return self.from_coefficients((element_A.coefficients[0] + element_B.coefficients[0]) % self.prime)

    #Donat un element del grup F_p (un FieldElement), ha de retornar el seu oposay additiu, és a dir, l'element que satisfà
    #que a+(-a)=0 (mod p)
    def negation(self, element):
        return self.from_coefficients((-element.coefficients[0]) % self.prime)

    #Donats dos elements del grup F_p (FieldElements), retorna el seu producte modul p
    def multiplication(self, element_A, element_B):
        return self.from_coefficients((element_A.coefficients[0] * element_B.coefficients[0]) % self.prime)

    #Donat un element del grup F_p (un FieldElement), ha de retornar l'invers multiplicatiu. El que fa és cridar a la funció auxiliar
    #bezout_identity_Z(a,b) que retorna alpha, beta i gcd tal que a · alpha + b · beta = gcd(a,b)
    def inverse(self, element):
        alpha, beta, gcd = bezout_identity_Z(element.coefficients[0], self.prime)
        return self.from_coefficients(alpha % self.prime)

    #Donat dos grups F_p i F_q, consideram que són iguals si p=q
    def __eq__(self, other):
        return self.prime == other.prime

    #Defineix com es calcula el valor de hash del grup F_p. S'ha de tenir en compte que el hash és únic per cada p diferent,
    #aleshores, dos grus amb el mateix p tenen el mateix hash
    def __hash__(self):
        return hash(self.prime)

    #Definim com es representa el grup quan l'imprimexes. Serà F_p
    def __repr__(self):
        return f'F_{self.prime}'