
import ecoh_bits



def ecoh_algorithm(message,mlen,n,blen,clen,ilen,m,E,identity,generator):

    # Primera fase. Input: M. Output: N
    padded_message, padded_len = ecoh_bits.pad_message(message, mlen, blen)

    # Segona fase. Input: N. Output: N_0,...,N_k-1
    Nk_blocks = ecoh_bits.split_into_blocks(padded_message, padded_len, blen)

    # Tercera fase. Input: N_0,...,N_k-1. Output: O_0,...,O_k-1
    Ok_blocks = ecoh_bits.index_blocks(Nk_blocks, ilen)

    # Cuarta fase. Input: N_0, ..., N_k-1. Output: O_k
    O_k = ecoh_bits.checksum_block(Nk_blocks, blen, padded_len, ilen)
    Ok_blocks.append(O_k)

    # Quinta fase. Input: O_0,...,O_k. Output: X_0,...,X_k
    Xk_blocks = []
    for Oi in Ok_blocks:
        Xi = ecoh_bits.build_x(Oi, m, clen, E)
        Xk_blocks.append(Xi)

    # Sexta fase. Input: X_0,...,X_k. Output: P_0,...,P_k
    Pk_blocks = []
    i = 0
    for Xi in Xk_blocks:
        if i == len(Xk_blocks) - 1:
            Pi = ecoh_bits.find_points_given_x_coordinate(E, Xi, m, O_k, blen)
            Pk_blocks.append(Pi)
        else:
            Pi = ecoh_bits.find_points_given_x_coordinate(E, Xi, m, Nk_blocks[i], blen)
            Pk_blocks.append(Pi)
        i = i + 1

    # Séptima fase. Input: P_0,...,P_k. Output: Q
    Q = ecoh_bits.sum_points(Pk_blocks)

    # Octava fase. Input: Q. Output: H
    outputH = ecoh_bits.calculate_output(Q, generator, n)
    return outputH

def compute_Q(message,mlen,blen,clen,ilen,m,E,identity):

    # Primera fase. Input: M. Output: N
    padded_message, padded_len = ecoh_bits.pad_message(message, mlen, blen)

    # Segona fase. Input: N. Output: N_0,...,N_k-1
    Nk_blocks = ecoh_bits.split_into_blocks(padded_message, padded_len, blen)

    # Tercera fase. Input: N_0,...,N_k-1. Output: O_0,...,O_k-1
    Ok_blocks = ecoh_bits.index_blocks(Nk_blocks, ilen)

    # Cuarta fase. Input: N_0, ..., N_k-1. Output: O_k
    O_k = ecoh_bits.checksum_block(Nk_blocks, blen, padded_len, ilen)
    Ok_blocks.append(O_k)

    # Quinta fase. Input: O_0,...,O_k. Output: X_0,...,X_k
    Xk_blocks = []
    for Oi in Ok_blocks:
        Xi = ecoh_bits.build_x(Oi, m, clen, E)
        Xk_blocks.append(Xi)

    # Sexta fase. Input: X_0,...,X_k. Output: P_0,...,P_k
    Pk_blocks = []
    i = 0
    for Xi in Xk_blocks:
        if i == len(Xk_blocks) - 1:
            Pi = ecoh_bits.find_points_given_x_coordinate(E, Xi, m, O_k, blen)
            Pk_blocks.append(Pi)
        else:
            Pi = ecoh_bits.find_points_given_x_coordinate(E, Xi, m, Nk_blocks[i], blen)
            Pk_blocks.append(Pi)
        i = i + 1

    # Séptima fase. Input: P_0,...,P_k. Output: Q
    Q = ecoh_bits.sum_points(Pk_blocks)

    return Q

def point_of_block(block,id,blen, ilen, clen, m, E, identity):
    # FASE 3 (indexació d'un sol bloc)
    Oi = (block << ilen) | id

    #FASE 5 (construcció coordenada x)
    x=ecoh_bits.build_x(Oi, m, clen, E)

    #FASE 6 (determinació del punt)
    Pi=ecoh_bits.find_points_given_x_coordinate(E, x, m, block, blen)

    return Pi

#Calcula X1 i X2 fixos per a l'atac d'aniversari basat en ECOH.
def compute_X1_X2_for_attack(mlen, blen, clen, ilen, m, E, identity):
    num_blocks=mlen//blen

    #Construim un missatge amb xor global 0. Per simplicitat, 0
    dummy_message=0

    # Primera fase. Input: dummy_message. Output: N
    padded_message, padded_len = ecoh_bits.pad_message(dummy_message, mlen, blen)

    # Segona fase. Input: N. Output: N_0,...,N_k-1
    Nk_blocks = ecoh_bits.split_into_blocks(padded_message, padded_len, blen)

    # Tercera fase. Input: N_0,...,N_k-1. Output: O_0,...,O_k-1
    Ok_blocks = ecoh_bits.index_blocks(Nk_blocks, ilen)

    # Cuarta fase. Input: N_0, ..., N_k-1. Output: O_k
    O_k = ecoh_bits.checksum_block(Nk_blocks, blen, padded_len, ilen)
    Ok_blocks.append(O_k)

    # Quinta fase. Input: O_0,...,O_k. Output: X_0,...,X_k
    Xk_blocks = []
    for Oi in Ok_blocks:
        Xi = ecoh_bits.build_x(Oi, m, clen, E)
        Xk_blocks.append(Xi)

    # Sexta fase. Input: X_0,...,X_k. Output: P_0,...,P_k
    Pk_blocks = []
    i = 0
    for Xi in Xk_blocks:
        if i == len(Xk_blocks) - 1:
            Pi = ecoh_bits.find_points_given_x_coordinate(E, Xi, m, O_k, blen)
            Pk_blocks.append(Pi)
        else:
            Pi = ecoh_bits.find_points_given_x_coordinate(E, Xi, m, Nk_blocks[i], blen)
            Pk_blocks.append(Pi)
        i = i + 1


    # X1 = punt associat al bloc de padding
    X1 = Pk_blocks[num_blocks]

    # X2 = punt checksum, darrer punt
    X2 = Pk_blocks[-1]

    return X1, X2
