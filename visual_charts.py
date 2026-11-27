import pandas as pd
import matplotlib.pyplot as plt
import os

# Ensure charts folder exists
os.makedirs("charts", exist_ok=True)

def load_results(csv_path="LT_EXP.csv"):
    return pd.read_csv(csv_path)

def plot_final_infected_vs_seed_fraction(df):
    plt.figure()
    for strategy in df["seed_strategy"].unique():
        subset = df[df["seed_strategy"] == strategy]
        plt.plot( subset["seed_pr"], subset["inf"], marker='o', label=strategy)

    plt.xlabel("Seed Fraction")
    plt.ylabel("Final Number of Infected Nodes")
    plt.title("Final Infection vs Seed Fraction")
    plt.legend()
    plt.grid(True)
    plt.savefig("charts/final_infected_vs_seed_fraction.png")
    plt.close()

def plot_final_infected_vs_threshold(df):
    plt.figure()
    for seed in df["seed_pr"].unique():
        subset = df[df["seed_pr"] == seed]
        plt.plot(subset["threshold"], subset["inf"], marker='o', label=f"seed={seed}")

    plt.xlabel("Threshold")
    plt.ylabel("Final Infected Nodes")
    plt.title("Final Infection vs Threshold")
    plt.legend()
    plt.grid(True)
    plt.savefig("charts/final_infected_vs_threshold.png")
    plt.close()

def plot_add_strategy_effect(df):
    plt.figure()
    for strategy in df["add_strategy"].unique():
        subset = df[df["add_strategy"] == strategy]
        plt.plot(subset["nodes_pr"], subset["inf"], marker='o', label=strategy)

    plt.xlabel("Percentage of Added Nodes")
    plt.ylabel("Final Infected Nodes")
    plt.title("Impact of Adding New Nodes on Diffusion")
    plt.legend()
    plt.grid(True)
    plt.savefig("charts/add_strategy_effect.png")
    plt.close()

def generate_all_charts(csv_path="LT_EXP.csv"):
    df = load_results(csv_path)
    plot_final_infected_vs_seed_fraction(df)
    plot_final_infected_vs_threshold(df)
    plot_add_strategy_effect(df)
