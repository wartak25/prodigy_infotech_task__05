import tkinter as tk
from tkinter import messagebox
import requests
from bs4 import BeautifulSoup
import csv
import os
import sys
import re


class ScraperApp:

    def __init__(self, root):
        self.root = root
        root.title("E-commerce Web Scraper")
        root.geometry("850x500")
        root.resizable(False, False)
        root.configure(bg="#f1f3f5")

        # ---------------- HEADER ----------------
        header = tk.Frame(root, bg="#212529", height=60)
        header.pack(fill="x")

        header_title = tk.Label(
            header,
            text="E-Commerce Scraper Tool",
            font=("Segoe UI", 18, "bold"),
            fg="white",
            bg="#212529"
        )
        header_title.pack(side="left", padx=20)

        # ---------------- SIDEBAR ----------------
        sidebar = tk.Frame(root, bg="#343a40", width=200)
        sidebar.pack(side="left", fill="y")

        sidebar_title = tk.Label(
            sidebar,
            text="MENU",
            font=("Segoe UI", 12, "bold"),
            fg="#adb5bd",
            bg="#343a40"
        )
        sidebar_title.pack(pady=20)

        self.scrape_btn = tk.Button(
            sidebar,
            text="▶ Start Scraping",
            command=self.scrape_website,
            font=("Segoe UI", 11, "bold"),
            bg="#0d6efd",
            fg="white",
            bd=0,
            padx=10,
            pady=10,
            cursor="hand2"
        )
        self.scrape_btn.pack(fill="x", padx=15, pady=5)

        self.open_btn = tk.Button(
            sidebar,
            text="📄 Open CSV",
            command=self.open_csv_file,
            font=("Segoe UI", 11),
            bg="#198754",
            fg="white",
            bd=0,
            padx=10,
            pady=10,
            cursor="hand2",
            state="disabled"
        )
        self.open_btn.pack(fill="x", padx=15, pady=5)

        # ---------------- MAIN AREA ----------------
        main = tk.Frame(root, bg="#f1f3f5")
        main.pack(side="right", expand=True, fill="both")

        form = tk.Frame(main, bg="white", padx=30, pady=30)
        form.pack(padx=30, pady=30, fill="both", expand=True)

        tk.Label(
            form,
            text="Target Website URL",
            font=("Segoe UI", 14, "bold"),
            bg="white",
            fg="#212529"
        ).pack(anchor="w")

        self.url_entry = tk.Entry(
            form,
            font=("Segoe UI", 13),
            width=50,
            bd=2,
            relief="groove"
        )
        self.url_entry.pack(pady=10, ipady=6)
        self.url_entry.insert(0, "http://books.toscrape.com/")

        info = tk.Label(
            form,
            text="This tool extracts Product Name, Price and Rating\n"
                 "from supported e-commerce pages.",
            font=("Segoe UI", 11),
            fg="#6c757d",
            bg="white",
            justify="left"
        )
        info.pack(anchor="w", pady=10)

        # ---------------- STATUS BAR ----------------
        self.status_bar = tk.Label(
            root,
            text="Status: Ready",
            font=("Segoe UI", 10),
            bg="#dee2e6",
            fg="#212529",
            anchor="w",
            padx=10
        )
        self.status_bar.pack(side="bottom", fill="x")

        self.filename = "products.csv"

    # ---------------- SCRAPING LOGIC (UNCHANGED) ----------------

    def scrape_website(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showerror("Error", "Please enter a URL")
            return

        self.status_bar.config(text="Status: Scraping data...")
        self.root.update()

        try:
            response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, "html.parser")
            cards = soup.find_all("article", class_="product_pod")

            data = []
            for card in cards:
                name = card.h3.a["title"]
                price = card.find("p", class_="price_color").text
                rating = card.find("p", class_=re.compile("star-rating"))["class"][1]
                data.append({"Name": name, "Price": price, "Rating": rating})

            if data:
                self.save_csv(data)
                self.status_bar.config(text="Status: Scraping completed successfully")
                self.open_btn.config(state="normal")
            else:
                messagebox.showinfo("Info", "No products found")

        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status_bar.config(text="Status: Error occurred")

    def save_csv(self, data):
        with open(self.filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["Name", "Price", "Rating"])
            writer.writeheader()
            writer.writerows(data)

    def open_csv_file(self):
        if sys.platform == "win32":
            os.startfile(self.filename)
        elif sys.platform == "darwin":
            os.system(f'open "{self.filename}"')
        else:
            os.system(f'xdg-open "{self.filename}"')


if __name__ == "__main__":
    root = tk.Tk()
    ScraperApp(root)
    root.mainloop()
