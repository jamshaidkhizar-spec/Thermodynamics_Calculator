import streamlit as st
import numpy as np
import math

# -----------------------------
# Global Constants
# -----------------------------
R_univ = 8.314462618  # J/(mol·K)

# -----------------------------
# Helper functions
# -----------------------------
def ideal_gas_molar(P=None, V=None, n=None, T=None):
    if [P, V, n, T].count(None) != 1:
        raise ValueError("Exactly one variable must be None.")
    if P is None:
        return n * R_univ * T / V
    elif V is None:
        return n * R_univ * T / P
    elif n is None:
        return P * V / (R_univ * T)
    elif T is None:
        return P * V / (n * R_univ)

def ideal_gas_specific(p=None, v=None, T=None, R=None):
    if R is None:
        raise ValueError("Need R from molecular weight or input.")
    if [p, v, T].count(None) != 1:
        raise ValueError("Exactly one variable must be None.")
    if p is None:
        return R * T / v
    elif v is None:
        return R * T / p
    elif T is None:
        return p * v / R

def isentropic_device(T1, p1, pressure_ratio, Cp, gamma, device="Compressor", eta=1.0):
    p2 = pressure_ratio * p1
    T2s = T1 * (pressure_ratio)**((gamma - 1.0) / gamma)
    if device == "Compressor":
        T2 = T1 + (T2s - T1) / eta
        w_specific = Cp * (T2 - T1)
    else:
        T2 = T1 - eta * (T1 - T2s)
        w_specific = Cp * (T1 - T2)
    return p2, T2s, T2, w_specific

def polytropic_process(p1, T1, p2, n, R):
    if abs(n - 1.0) < 1e-6:
        T2 = T1
        w = R * T1 * math.log(p1 / p2)
    else:
        T2 = T1 * (p2/p1)**((n - 1.0)/n)
        w = (R * (T2 - T1)) / (1.0 - n)
    return T2, w

def LMTD(Th_in, Th_out, Tc_in, Tc_out, config="Counter"):
    if config == "Counter":
        dT1 = Th_in - Tc_out
        dT2 = Th_out - Tc_in
    else:
        dT1 = Th_in - Tc_in
        dT2 = Th_out - Tc_out
    if dT1 * dT2 <= 0:
        raise ValueError("Temperature cross detected, LMTD not defined.")
    if abs(dT1 - dT2) < 1e-6:
        return (dT1 + dT2) / 2.0
    else:
        return (dT1 - dT2) / math.log(dT1 / dT2)

# -----------------------------
# Streamlit App
# -----------------------------
st.title("🔧 Thermodynamics Calculator")

menu = st.sidebar.radio(
    "Select Calculation",
    ["Ideal Gas (Molar Form)", 
     "Ideal Gas (Specific Form)", 
     "Isentropic Device", 
     "Polytropic Process", 
     "Heat Exchanger LMTD"]
)

# ---- Ideal Gas (Molar Form)
if menu == "Ideal Gas (Molar Form)":
    st.subheader("Ideal Gas Law (PV = nRT)")
    P = st.number_input("Pressure P (Pa)", value=101325.0)
    V = st.number_input("Volume V (m³)", value=0.0224)
    n = st.number_input("Moles n (mol)", value=1.0)
    T = st.number_input("Temperature T (K)", value=273.15)
    unknown = st.selectbox("Which variable to solve for?", ["P","V","n","T"])
    values = {"P":P, "V":V, "n":n, "T":T}
    values[unknown] = None
    if st.button("Calculate"):
        result = ideal_gas_molar(**values)
        st.success(f"{unknown} = {result:.4f}")

# ---- Ideal Gas (Specific Form)
elif menu == "Ideal Gas (Specific Form)":
    st.subheader("Ideal Gas Specific Form (p·v = R·T)")
    p = st.number_input("Pressure p (Pa)", value=101325.0)
    v = st.number_input("Specific Volume v (m³/kg)", value=0.001)
    T = st.number_input("Temperature T (K)", value=300.0)
    R = st.number_input("Gas constant R (J/kg·K)", value=287.0)
    unknown = st.selectbox("Which variable to solve for?", ["p","v","T"])
    values = {"p":p, "v":v, "T":T, "R":R}
    values[unknown] = None
    if st.button("Calculate"):
        result = ideal_gas_specific(**values)
        st.success(f"{unknown} = {result:.4f}")

# ---- Isentropic Device
elif menu == "Isentropic Device":
    st.subheader("Isentropic Compressor/Turbine")
    device = st.selectbox("Device Type", ["Compressor","Turbine"])
    T1 = st.number_input("Inlet Temperature T1 (K)", value=300.0)
    p1 = st.number_input("Inlet Pressure p1 (kPa)", value=100.0)
    pr = st.number_input("Pressure Ratio", value=10.0)
    Cp = st.number_input("Cp (J/kg·K)", value=1005.0)
    gamma = st.number_input("Gamma", value=1.4)
    eta = st.number_input("Isentropic Efficiency (0-1)", value=0.85)
    if st.button("Calculate"):
        p2, T2s, T2, w = isentropic_device(T1, p1, pr, Cp, gamma, device, eta)
        st.success(f"p2={p2:.2f} kPa, T2s={T2s:.2f} K, T2={T2:.2f} K, work={w:.2f} J/kg")

# ---- Polytropic Process
elif menu == "Polytropic Process":
    st.subheader("Polytropic Process")
    p1 = st.number_input("Initial Pressure p1 (kPa)", value=100.0)
    T1 = st.number_input("Initial Temperature T1 (K)", value=300.0)
    p2 = st.number_input("Final Pressure p2 (kPa)", value=500.0)
    n = st.number_input("Polytropic Index n", value=1.3)
    R = st.number_input("Gas constant R (J/kg·K)", value=287.0)
    if st.button("Calculate"):
        T2, w = polytropic_process(p1, T1, p2, n, R)
        st.success(f"T2={T2:.2f} K, Work={w:.2f} J/kg")

# ---- Heat Exchanger LMTD
elif menu == "Heat Exchanger LMTD":
    st.subheader("Heat Exchanger - Log Mean Temperature Difference")
    Th_in = st.number_input("Hot Inlet Temp (°C)", value=120.0)
    Th_out = st.number_input("Hot Outlet Temp (°C)", value=80.0)
    Tc_in = st.number_input("Cold Inlet Temp (°C)", value=20.0)
    Tc_out = st.number_input("Cold Outlet Temp (°C)", value=60.0)
    config = st.selectbox("Configuration", ["Counter","Parallel"])
    if st.button("Calculate"):
        try:
            lmtd = LMTD(Th_in, Th_out, Tc_in, Tc_out, config)
            st.success(f"LMTD = {lmtd:.2f} °C")
        except Exception as e:
            st.error(str(e))
