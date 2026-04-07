import os
import sys
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from PIL import Image, ImageTk

from app.ui.api_client import APIClientError, LocalAPIClient


class LoLPlayerGUI:
    def __init__(self):
        self.api_client = LocalAPIClient()
        self.current_data = []
        self.tier_images = {}
        self.selected_player_index = None

        self.root = tk.Tk()
        self.root.title("LoL 玩家牌位資料")
        self.root.geometry("600x700")
        self.root.iconbitmap(self.resource_path("lol_icon.ico"))

        self.load_tier_images()
        self.setup_ui()
        self.fetch_player_data_threaded()

    def load_tier_images(self):
        image_folder = self.resource_path("tier_images")
        tier_files = {
            "IRON": "iron.png",
            "BRONZE": "bronze.png",
            "SILVER": "silver.png",
            "GOLD": "gold.png",
            "PLATINUM": "platinum.png",
            "EMERALD": "emerald.png",
            "DIAMOND": "diamond.png",
            "MASTER": "master.png",
            "GRANDMASTER": "grandmaster.png",
            "CHALLENGER": "challenger.png",
            "UNRANKED": "unranked.png",
        }

        try:
            for tier, filename in tier_files.items():
                image_path = os.path.join(image_folder, filename)
                if not os.path.exists(image_path):
                    print(f"找不到圖片: {image_path}")
                    continue

                pil_image = Image.open(image_path)
                pil_image = pil_image.resize((30, 30), Image.Resampling.LANCZOS)
                self.tier_images[tier] = ImageTk.PhotoImage(pil_image)
        except ImportError:
            print("PIL/Pillow 尚未安裝，請先執行: pip install Pillow")
        except Exception as exc:
            print(f"載入圖片時發生錯誤: {exc}")

    def get_tier_image(self, tier):
        if not tier:
            return self.tier_images.get("UNRANKED")

        return self.tier_images.get(tier, self.tier_images.get("UNRANKED"))

    def resource_path(self, relative_path):
        if getattr(sys, "frozen", False):
            base_path = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
        else:
            base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

        return os.path.join(base_path, "assets", relative_path)

    def setup_ui(self):
        self.status_label = tk.Label(self.root, text="載入中...", fg="blue")
        self.status_label.pack(pady=5)

        self.progress = ttk.Progressbar(self.root, mode="indeterminate")
        self.progress.pack(pady=5, fill="x", padx=20)

        list_frame = tk.Frame(self.root)
        list_frame.pack(pady=10, padx=20, fill="both", expand=True)

        canvas = tk.Canvas(list_frame, height=250)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda event: canvas.configure(scrollregion=canvas.bbox("all")),
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        canvas.bind(
            "<Enter>",
            lambda event: canvas.bind_all(
                "<MouseWheel>",
                lambda mouse_event: canvas.yview_scroll(int(-1 * (mouse_event.delta / 120)), "units"),
            ),
        )
        canvas.bind("<Leave>", lambda event: canvas.unbind_all("<MouseWheel>"))

        input_frame = tk.LabelFrame(self.root, text="新增玩家", padx=10, pady=10)
        input_frame.pack(pady=10, padx=20, fill="x")

        name_frame = tk.Frame(input_frame)
        name_frame.pack(fill="x", pady=2)
        tk.Label(name_frame, text="玩家名稱:", width=10, anchor="w").pack(side=tk.LEFT)
        self.player_name_entry = tk.Entry(name_frame, width=25)
        self.player_name_entry.pack(side=tk.LEFT, padx=(5, 0), fill="x", expand=True)

        tag_frame = tk.Frame(input_frame)
        tag_frame.pack(fill="x", pady=2)
        tk.Label(tag_frame, text="標籤:", width=10, anchor="w").pack(side=tk.LEFT)
        self.tag_entry = tk.Entry(tag_frame, width=25)
        self.tag_entry.pack(side=tk.LEFT, padx=(5, 0), fill="x", expand=True)

        note_frame = tk.Frame(input_frame)
        note_frame.pack(fill="x", pady=2)
        tk.Label(note_frame, text="備註:", width=10, anchor="w").pack(side=tk.LEFT)
        self.note_entry = tk.Entry(note_frame, width=25)
        self.note_entry.pack(side=tk.LEFT, padx=(5, 0), fill="x", expand=True)

        hint_label = tk.Label(
            input_frame,
            text="例如: 玩家名稱 'Faker', 標籤 '3281', 備註 '本尊'",
            fg="gray",
            font=("Arial", 8),
        )
        hint_label.pack(pady=(5, 0))

        self.player_name_entry.bind("<Return>", lambda event: self.add_player_threaded())
        self.tag_entry.bind("<Return>", lambda event: self.add_player_threaded())
        self.note_entry.bind("<Return>", lambda event: self.add_player_threaded())

        self.player_name_entry.bind("<Tab>", lambda event: self.tag_entry.focus_set())
        self.tag_entry.bind("<Tab>", lambda event: self.note_entry.focus_set())

        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)

        self.add_button = tk.Button(
            button_frame,
            text="新增玩家",
            command=self.add_player_threaded,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 9),
        )
        self.add_button.pack(side=tk.LEFT, padx=5)

        self.delete_button = tk.Button(
            button_frame,
            text="刪除選取玩家",
            command=self.delete_player_threaded,
            bg="#f44336",
            fg="white",
            font=("Arial", 9),
        )
        self.delete_button.pack(side=tk.LEFT, padx=5)

        self.update_button = tk.Button(
            button_frame,
            text="更新資料",
            command=self.update_player_data_threaded,
            bg="#2196F3",
            fg="white",
            font=("Arial", 9),
        )
        self.update_button.pack(side=tk.LEFT, padx=5)

        self.refresh_button = tk.Button(
            button_frame,
            text="重新載入",
            command=self.fetch_player_data_threaded,
            bg="#FF9800",
            fg="white",
            font=("Arial", 9),
        )
        self.refresh_button.pack(side=tk.LEFT, padx=5)

    def set_loading(self, loading, message="處理中..."):
        if loading:
            self.status_label.config(text=message, fg="blue")
            self.progress.start()
            state = "disabled"
        else:
            self.progress.stop()
            state = "normal"

        self.add_button.config(state=state)
        self.delete_button.config(state=state)
        self.update_button.config(state=state)
        self.refresh_button.config(state=state)
        self.player_name_entry.config(state=state)
        self.tag_entry.config(state=state)
        self.note_entry.config(state=state)

    def show_success(self, message):
        self.status_label.config(text=message, fg="green")
        self.root.after(3000, lambda: self.status_label.config(text="就緒", fg="black"))

    def show_error(self, message):
        self.status_label.config(text=f"錯誤: {message}", fg="red")
        messagebox.showerror("錯誤", message)

    def clear_input_fields(self):
        self.player_name_entry.delete(0, tk.END)
        self.tag_entry.delete(0, tk.END)
        self.note_entry.delete(0, tk.END)
        self.player_name_entry.focus_set()

    def validate_input(self):
        player_name = self.player_name_entry.get().strip()
        tag = self.tag_entry.get().strip()
        note = self.note_entry.get().strip()

        if not player_name:
            self.show_error("請先輸入玩家名稱")
            self.player_name_entry.focus_set()
            return None, None, None

        if not tag:
            self.show_error("請先輸入標籤")
            self.tag_entry.focus_set()
            return None, None, None

        return player_name, tag, note

    def run_background(self, target):
        threading.Thread(target=target, daemon=True).start()

    def fetch_player_data_threaded(self):
        self.set_loading(True, "載入玩家資料...")

        def background_fetch():
            try:
                data = self.api_client.get_players()
                self.root.after(0, self.handle_fetch_success, data)
            except APIClientError as exc:
                self.root.after(0, self.handle_fetch_error, exc.message)
            except Exception as exc:
                self.root.after(0, self.handle_fetch_error, f"載入失敗: {exc}")

        self.run_background(background_fetch)

    def handle_fetch_success(self, data):
        self.set_loading(False)
        self.display_data(data)
        self.show_success(f"載入完成，共 {len(data)} 個玩家")

    def handle_fetch_error(self, error_msg):
        self.set_loading(False)
        self.show_error(error_msg)

    def display_data(self, data):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        self.current_data = data

        if not data:
            no_data_label = tk.Label(
                self.scrollable_frame,
                text="沒有玩家資料",
                font=("Arial", 12),
                fg="gray",
            )
            no_data_label.pack(pady=20)
            return

        for index, player in enumerate(data):
            player_frame = tk.Frame(self.scrollable_frame, relief="ridge", bd=1, padx=10, pady=5)
            player_frame.pack(fill="x", pady=2, padx=5)

            player_id = player.get("player_id", "N/A")
            tier = player.get("tier") if player.get("tier") is not None else "UNRANKED"
            rank = player.get("rank", "")
            points = player.get("points", 0)
            note = player.get("note", "")

            main_info_frame = tk.Frame(player_frame)
            main_info_frame.pack(fill="x")

            left_frame = tk.Frame(main_info_frame)
            left_frame.pack(side="left", fill="x", expand=True)

            tag = player.get("tag_line", "")
            player_display_text = f"玩家: {player_id}"
            if tag:
                player_display_text += f" #{tag}"

            name_label = tk.Label(left_frame, text=player_display_text, font=("Arial", 11, "bold"), anchor="w")
            name_label.pack(anchor="w")

            if note:
                note_label = tk.Label(left_frame, text=f"({note})", font=("Arial", 9), fg="gray", anchor="w")
                note_label.pack(anchor="w", pady=(0, 2))

            rank_frame = tk.Frame(main_info_frame)
            rank_frame.pack(side="right")

            rank_text = f"{tier}"
            if rank:
                rank_text += f" {rank}"
            if points is not None:
                rank_text += f" ({points} LP)"

            rank_label = tk.Label(rank_frame, text=rank_text, font=("Arial", 10), anchor="e")
            rank_label.pack(side="left", padx=(0, 5))

            tier_image = self.get_tier_image(tier)
            if tier_image:
                image_label = tk.Label(rank_frame, image=tier_image)
                image_label.pack(side="left")

            def on_click(event, selected_index=index):
                self.select_player(selected_index)

            player_frame.bind("<Button-1>", on_click)
            main_info_frame.bind("<Button-1>", on_click)
            for child in main_info_frame.winfo_children():
                child.bind("<Button-1>", on_click)
                for grandchild in child.winfo_children():
                    grandchild.bind("<Button-1>", on_click)

    def select_player(self, index):
        for widget in self.scrollable_frame.winfo_children():
            if isinstance(widget, tk.Frame):
                widget.configure(bg="SystemButtonFace")

        if index < len(self.scrollable_frame.winfo_children()):
            selected_frame = self.scrollable_frame.winfo_children()[index]
            selected_frame.configure(bg="lightblue")
            self.selected_player_index = index

    def update_player_data_threaded(self):
        self.set_loading(True, "更新資料中...")

        def background_update():
            try:
                response_data = self.api_client.refresh_players()
                self.root.after(0, self.handle_update_success, response_data)
            except APIClientError as exc:
                self.root.after(0, self.handle_update_error, exc.message)
            except Exception as exc:
                self.root.after(0, self.handle_update_error, f"更新失敗: {exc}")

        self.run_background(background_update)

    def handle_update_success(self, response_data=None):
        response_data = response_data or {}
        failed_players = response_data.get("failed_players", [])

        if failed_players:
            failed_text = ", ".join(failed_players[:3])
            if len(failed_players) > 3:
                failed_text += " ..."
            self.show_success(f"更新完成，部分帳號失敗: {failed_text}")
        else:
            self.show_success("資料更新成功")

        self.fetch_player_data_threaded()

    def handle_update_error(self, error_msg):
        self.set_loading(False)
        self.show_error(error_msg)

    def add_player_threaded(self):
        player_name, tag, note = self.validate_input()
        if not player_name or not tag:
            return

        self.set_loading(True, f"新增玩家 {player_name}...")

        def background_add():
            try:
                self.api_client.add_player(player_name, tag, note)
                refresh_result = self.api_client.refresh_players()
                self.root.after(0, self.handle_add_success, refresh_result)
            except APIClientError as exc:
                self.root.after(0, self.handle_add_error, exc.message)
            except Exception as exc:
                self.root.after(0, self.handle_add_error, f"新增失敗: {exc}")

        self.run_background(background_add)

    def handle_add_success(self, refresh_result=None):
        refresh_result = refresh_result or {}
        failed_players = refresh_result.get("failed_players", [])
        if failed_players:
            failed_text = ", ".join(failed_players[:3])
            if len(failed_players) > 3:
                failed_text += " ..."
            self.show_success(f"玩家新增成功，但部分更新失敗: {failed_text}")
        else:
            self.show_success("玩家新增成功")

        self.clear_input_fields()
        self.fetch_player_data_threaded()

    def handle_add_error(self, error_msg):
        self.set_loading(False)
        self.show_error(error_msg)

    def delete_player_threaded(self):
        if self.selected_player_index is None:
            self.show_error("請先選取一個玩家")
            return

        if not self.current_data:
            self.show_error("沒有玩家資料")
            return

        if self.selected_player_index >= len(self.current_data):
            self.show_error("選取的玩家不存在")
            return

        player = self.current_data[self.selected_player_index]
        player_id = player.get("player_id")
        tag_line = player.get("tag_line")

        if not player_id:
            self.show_error("玩家 ID 不正確")
            return

        if not tag_line:
            self.show_error("標籤不正確")
            return

        player_display_name = f"{player_id}#{tag_line}"

        if not messagebox.askyesno("確認刪除", f"確定要刪除玩家 '{player_display_name}' 嗎？"):
            return

        self.set_loading(True, f"刪除玩家 {player_display_name}...")

        def background_delete():
            try:
                self.api_client.delete_player(player_id, tag_line)
                self.root.after(0, self.handle_delete_success, player_display_name)
            except APIClientError as exc:
                self.root.after(0, self.handle_delete_error, exc.message)
            except Exception as exc:
                self.root.after(0, self.handle_delete_error, f"刪除失敗: {exc}")

        self.run_background(background_delete)

    def handle_delete_success(self, player_id):
        self.show_success(f"玩家 {player_id} 刪除成功")
        self.selected_player_index = None
        self.fetch_player_data_threaded()

    def handle_delete_error(self, error_msg):
        self.set_loading(False)
        self.show_error(error_msg)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = LoLPlayerGUI()
    app.run()
