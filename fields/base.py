#CODI PEDRO BIBILONI + COMENTAT PER PAULA

from curves.finitegroup import FiniteGroup

#Aquest arxiu conté dues classes per a la definició deñ grup

#Primera classe: defineix la interfície que han d'implementar els grups
class BaseFiniteField:

    #Caché per arrels quadrades. Li diu que x^2 --> {x, -x}
    def __init__(self):
        self._square_roots = None


    #El coeficients són els elements del grup. Convertiran from_coefficients(5) a l'element 5 mod p si estam a F_p
    def from_coefficients(self, *coefficients):
        raise NotImplementedError

    #Iterador per tots els elements del grup, és a dir, per enumerar les n arrels
    def field_elements(self):
        raise NotImplementedError


    #Operador suma
    def addition(self, element_A, element_B):
        raise NotImplementedError

    #Operador negació
    def negation(self, element):
        raise NotImplementedError

    #Operador producte
    def multiplication(self, element_A, element_B):
        raise NotImplementedError

    #Operador invers
    def inverse(self, element):
        raise NotImplementedError

    #Arrels quadrades --> precomputa un diccionari fent un bucle per tots el elements i guardant e^2
    def square_root(self, n):
        if self._square_roots is None:
            # Precompute all square roots in field
            self._square_roots = {}
            for element in self.field_elements():
                squared = element * element
                self._square_roots[squared] = self._square_roots.get(squared, []) + [element]
        return self._square_roots.get(self.from_coefficients(n), [])

    #Llista les n-arrels de la unitat, és a dir, elements a tals que a^n=1
    def nth_roots(self, n):
        return [
            element
            for element in self.field_elements()
            if (element ** n) == self.from_coefficients(1)
        ]

    #Filtra les n-arrels primitives (és a dir, l'ordre dels quals és exactament n)
    def primitive_nth_roots(self, n):
        primitive_roots = self.nth_roots(n)
        orders = {}
        for root in primitive_roots:
            orders[root] = 1
            result = root
            while result != self.from_coefficients(1):
                result = result * root
                orders[root] += 1
        return [root for root, order in orders.items() if order == n]

    def group_nth_roots(self, n):
        return FiniteGroup(
            group_elements=self.nth_roots(n),
            identity_element=self.from_coefficients(1),
            operation=lambda a, b: a * b,
            inverse=lambda a: 1 / a,
        )


class FieldElement:
    """ Implement pair a + b · alpha, where alpha is a 3th primitive root of unity. ---> DE QUÈ SERVEIX???"""
    def __init__(self, field, *coefficients):
        if any(not isinstance(value, int) for value in coefficients):
            raise ValueError(f'All coefficients must be integer (but {coefficients=}).')
        self.coefficients = coefficients
        self.field = field

    #Coerció d'altres valors
    def _sanitize_other(self, other):
        if isinstance(other, self.__class__) and self.field == other.field:
            return other
        elif isinstance(other, self.__class__) and self.field != other.field:
            raise ValueError('Fields do not match')
        return self.field.from_coefficients(other)

    #Suma d'elements del grup
    def __add__(self, other):
        return self.field.addition(self, self._sanitize_other(other))

    #Si no li va bé fer la suma anterior perquè per exemple sigui un enter, farà aquesta, que és la suma inversa
    def __radd__(self, other):
        return self + other

    #Resta
    def __sub__(self, other):
        return self.field.addition(self, self.field.negation(self._sanitize_other(other)))

    def __neg__(self):
        return self.field.negation(self)

    def __rsub__(self, other):
        return self._sanitize_other(other) - self

    #Multiplicació
    def __mul__(self, other):
        return self.field.multiplication(self, self._sanitize_other(other))

    def __rmul__(self, other):
        return self * other

    #POtència i doblar+multiplicar
    def __pow__(self, other):
        assert isinstance(other, int)
        base = self if other >= 0 else self.field.inverse(self)
        exp = abs(other)
        # double-and-add exponentiation:
        result = self.field.from_coefficients(1)
        for bit in bin(exp)[2:]:    # Avoid '0b' prefix
            result = result * result
            if bit == '1':
                result = result * base
        return result

    #Divisió com multiplicar per la inversa
    def __truediv__(self, other):
        return self.field.multiplication(self, self.field.inverse(self._sanitize_other(other)))

    def __rtruediv__(self, other):
        return self._sanitize_other(other) / self

    #Igualtat i mateixos coeficients
    def __eq__(self, other):
        try:
            other = self._sanitize_other(other)
        except ValueError:
            return False
        return self.coefficients == other.coefficients and self.field == other.field

    #representació
    def __repr__(self):
        n = len(self.coefficients)
        if n == 1: #1 coef --> a
            return f'{self.coefficients[0]}'
        elif n == 2: #2 coefs --> a + alpha · b
            return f'({self.coefficients[0]}+{self.coefficients[1]}·α)'
        else: #més coefs --> intenta a +...+... alpha_i
            return f'({self.coefficients[0]}+' + '+'.join(f'{self.coefficients[1]}·α_{i})' for i in range(1, n)) + ")"

    #Permet usar elements del camp com a claus de diccionari / elements de set
    def __hash__(self):
        return hash((self.coefficients, self.field))