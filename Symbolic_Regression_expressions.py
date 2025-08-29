def disk_mass_rea(Lambda_tilde):
    """Radice et al. (2018) formula"""
    
    '''
    Dataset + fitting formulae:
    D. Radice, A. Perego, K. Hotokezaka, S. A. Fromm, S. Bernuzzi, and L. F. Roberts, ApJ 869, 130 (2018).
    COMPLEXITY: 12
    '''
    alpha = 0.084
    beta = 0.127
    gamma = 567.1
    delta = 405.14
    m_disk = alpha + beta * np.tanh((Lambda_tilde - gamma) / delta)
    return max(1e-3, m_disk)

def disk_mass_cea(Mtot, Mthr):
    """Coughlin et al. (2019) formula"""
    '''
    dataset: D. Radice, A. Perego, K. Hotokezaka, S. A. Fromm, S. Bernuzzi, and L. F. Roberts, ApJ 869, 130 (2018).

    Fitting formulae: M. W. Coughlin, T. Dietrich, B. Margalit, and B. D. Metzger, MNRAS 489, L91 (2019)
    COMPLEXITY: 18
    '''
    a = -31.335
    b = -0.9760
    c = 1.0474
    d = 0.05957
    x = a * (1 + b * np.tanh((c - Mtot / Mthr) / d))
    return max(1e-3, 10 ** x)
    
def disk_mass_kf20(M1, C1):
    """Krüger & Foucart (2020) formula"""
    '''
    Dataset: D. Radice, A. Perego, K. Hotokezaka, S. A. Fromm, S. Bernuzzi, and L. F. Roberts, ApJ 869, 130 (2018). + K. Kiuchi, K. Kyutoku, M. Shibata, and K. Taniguchi, ApJ 876, L31 (2019).

    fitting formulae: Krüger & Foucart (2020)
    COMPLEXITY:11
    '''
    a = -8.1324
    c = 1.4820
    d = 1.7784
    term = (a * C1 + c)
    m_disk = M1 * max(5e-4, term ** d)
    return m_disk

def disk_mass_dietrich20(Mtot, Mthr, q0):
    ' Dietrich et al. 2020 ' 
    '''
    Dataset:  73 numerical relativity simulations performed by Kiuchi et al. [18], Radice et al. [9], Dietrich et al. [17], and Hotokezaka et al. [25].

    fitting formulae: T. Dietrich, M. W. Coughlin, P. T. H. Pang, M. Bulla, J. Heinzel, L. Issa, I. Tews, and S. Antier, Multimessenger constraints on the neutron-star equation of state and the hubble constant, Science 370, 1450–1453 (2020).

    COMPLEXITY: 32
    '''
    a0 = -1.581
    delta_a = -2.439

    b0 = -0.538
    delta_b = -0.406

    c = 0.953
    d = 0.0417
    beta = 3.910
    Qtrans = 0.900
    qsi = 1/2*np.tanh(beta*(q0-Qtrans))
    a = a0 + delta_a*qsi
    b = b0 + delta_b*qsi

    log10mdisk = max(-3,a*(1+b*np.tanh((c-(Mtot/Mthr))/(d))))

    return 10**log10mdisk

def disk_mass_lund25(C1):
    #complexity=12
    alpha = -1.27
    beta = 68.01
    gamma = -11.72
    delta = -1.98

    log10mdisk = (alpha*np.tanh((beta*C1)+gamma))+delta

    return 10**log10mdisk

def Template_kruger_LLM_Mdisk(M1, M2, C1, C2, q0 ,Lambda_tilde):
    """
    Compute the symbolic regression output using the provided template expression.

    Parameters:
    - M1, M2: float, gravitational masses of the binary components
    - C1, C2: float, compactnesses of the binary components
    - q0: float, mass ratio (e.g., M2/M1)
    - Lambda_tilde: float, effective tidal deformability

    Returns:
    - result: float, the computed output (e.g., Mdisk)
    """
    # Define sub-expressions
    def f(q0, C1):
        return C1**(6.911347)
    
    def g(C1, Lambda_tilde):
        return np.exp(C1)
    
    def h(M1, M2):
        return M2  # #2
    
    def t(q0):
        return -432.73465  # constant, independent of q0
    #'f = #2 ^ 6.911347; g = exp(#1); h = #2; t = -432.73465; p1 = [18170.047, -6.031138, -0.02342195]; p2 = [-0.017214041, -0.3142357]')
    # Parameters
    p1 = [18170.047, -6.031138, -0.02342195]  # p1[1], p1[2], p1[3]
    p2 = [-0.017214041, -0.3142357]           # p2[1], p2[2]

    # Compute each term
    f_val = f(q0, C1)
    g_val = g(C1, Lambda_tilde)
    h_val = h(M1, M2)
    t_val = t(q0)

    # Apply the template combination
    result = (
        p1[0] * f_val +  # p1[1]*f(...)
        p1[1] * g_val +  # p1[2]*g(...)
        p1[2] * h_val +  # p1[3]*h(...)
        p2[0] * t_val +  # p2[1]*t(...)
        p2[1]            # p2[2]
    )

    return result

    
def Template_kruger_core_Mdisk(M1, M2, C1, C2, q0, Lambda_tilde):
    
    """
    Compute the disk ejecta mass (Mdisk) using a custom template expression.

    Parameters:
    - M1, M2: float, masses of the binary components
    - C1, C2: float, compactnesses of the binary components
    - q0: float, mass ratio
    - Lambda_tilde: float, tidal deformability

    Returns:
    - Mdisk: float, computed disk ejecta mass
    """

    # Define functions
    def f(M1, C1):
        return M1
    
    def g(M2, C2):
        return M2
    
    def t(Lambda_tilde, q0):
        return np.sqrt(Lambda_tilde/ q0)/q0

    # Parameters
    p1 = [0.08627477, -0.02552778]     # p1[0] = unused, p1[1] = 0.0955, p1[2] = 0.5065
    p2 = [-0.23576303, 0.009605767] # p2[0] = unused, p2[1] = -0.6490, p2[2] = 0.0222

    # Compute each term
    f_val = f(M1, C1)
    g_val = g(M2, C2)
    t_val = t(Lambda_tilde, q0)

    # Combine according to template
    Mdisk = p1[0] * f_val + p1[1] * g_val + p2[1] * t_val + p2[0]

    return Mdisk


def Template_kruger_all_Mdisk(M1, M2, C1, C2, q0, Lambda_tilde):
    """
    Compute output from symbolic regression model based on given template.

    Parameters:
    - M1, M2: float, gravitational masses [Msun]
    - C1, C2: float, compactnesses
    - q0: float, mass ratio (M2 / M1)
    - Lambda_tilde: float, tidal deformability

    Returns:
    - result: float, evaluated output (e.g., M_disk)
    """

    # Define expressions
    def f(M1, C1):
        return min(C1, 0.17396432)
    
    def g(M2, C2):
        return 2.092376  # constant
    
    def t(q0, Lambda_tilde):
        return np.tan(Lambda_tilde+0.7683385)

    # Parameters
    p1 = [-5.4588046, 0.41638827]  # p1[1], p1[2]
    p2 = [0.0822834, 0.0017339541] # p2[1], p2[2]

    # Compute terms
    f_val = f(M1, C1)
    g_val = g(M2, C2)
    t_val = t(q0, Lambda_tilde)

    # Apply template combination
    result = (
        p1[0] * f_val +   # p1[1] * f
        p1[1] * g_val +   # p1[2] * g
        p2[1] * t_val +   # p2[2] * t
        p2[0] )

    return result
    
def Template_kruger_ext_Mdisk(M1, M2, C1, C2, q0, Lambda_tilde):
    """
    Compute model output using the symbolic regression template.

    Parameters:
    - M1, M2: float, gravitational masses of binary components
    - C1, C2: float, compactnesses
    - q0: float, mass ratio (M2/M1)
    - Lambda_tilde: float, tidal deformability

    Returns:
    - float: evaluated result (e.g., M_disk)
    """

    # Define the symbolic expressions
    def f(M1, C1):
        return min(C1, 0.176605)
    
    def g(M2, C2):
        return min(0.16353913, C2)
    
    def t(q0, Lambda_tilde):
        return Lambda_tilde

    # Parameters
    p1 = [-4.340986, 0.5809949]      # p1[1], p1[2]
    p2 = [0.66565466, 3.956226e-5]   # p2[1], p2[2]

    # Compute values for each expression
    f_val = f(M1, C1)
    g_val = g(M2, C2)
    t_val = t(q0, Lambda_tilde)

    # Combine using the template expression
    result = (
        p1[0] * f_val +
        p1[1] * g_val +
        p2[1] * t_val +
        p2[0]
    )

    return result


def free_kruger_core_Mdisk(M1, M2, C1, C2, q0, Lambda_tilde):
    #complexity 8
    result = abs((0.112583645 / C1) - 0.6025628) - 0.017723698
    return result

    
def free_kruger_ext_Mdisk(M1, M2, C1, C2, q0, Lambda_tilde):
    #complexity 9
    numerator = max(M1 * (0.17502382 - C1), 0.0013638989)
    result = numerator / 0.23084885
    return result
    
    
def free_kruger_all_Mdisk(M1, M2, C1, C2, q0, Lambda_tilde):
    #complexity = 8
    """
    Evaluate the expression:
    tanh(max(0.006218027, (0.17626564 - C1) / 0.192009))

    Parameters:
    - C1: float, compactness

    Returns:
    - result: float, evaluated expression
    """
    inner = max(0.006218027, (0.17626564 - C1) / 0.192009)
    result = np.tanh(inner)
    return result

def free_kruger_ext_M1M2_Mdisk(M1, M2, Lambda_tilde):
    """
    Evaluate the expression:
    min(0.2675787, (Lambda_tilde * 0.0006161972) / M1**3) - (0.15077572 / M2**3)

    Parameters:
    - M1: float, mass of the primary component [Msun]
    - M2: float, mass of the secondary component [Msun]
    - Lambda_tilde: float, tidal deformability

    Returns:
    - result: float, evaluated expression

    COMPLEXITY:13
    """
    term1 = min(0.2675787, (Lambda_tilde * 0.0006161972) / (M1 ** 3))
    term2 = 0.15077572 / (M2 ** 3)
    result = term1 - term2
    return result
    