import tkinter as tk
from tkinter import messagebox, ttk
import requests
import os , time
import threading
from PIL import Image, ImageTk

class LoLPlayerGUI:
    def __init__(self):
        self.current_data = []
        self.tier_images = {}  # tire images
        self.selected_player_index = None  
        
        self.root = tk.Tk()
        self.root.title("LoL 玩家牌位資料")
        self.root.geometry("600x700")
        self.root.iconbitmap(r"./lol_icon.ico")

        self.load_tier_images()
        self.setup_ui()
        
        #display data when boot up
        self.fetch_player_data_threaded()

    def load_tier_images(self):
        
        # tier images path
        image_folder = r"./tier_images"
        
        tier_files = {
            'IRON': 'iron.png',
            'BRONZE': 'bronze.png', 
            'SILVER': 'silver.png',
            'GOLD': 'gold.png',
            'PLATINUM': 'platinum.png',
            'EMERALD': 'emerald.png',
            'DIAMOND': 'diamond.png',
            'MASTER': 'master.png',
            'GRANDMASTER': 'grandmaster.png',
            'CHALLENGER': 'challenger.png',
            'UNRANKED': 'unranked.png'
        }
        
        try:
            for tier, filename in tier_files.items():
                image_path = os.path.join(image_folder, filename)
                if os.path.exists(image_path):
                    
                    pil_image = Image.open(image_path)
                    pil_image = pil_image.resize((30, 30), Image.Resampling.LANCZOS)
                    #pil_image to TKinter object
                    self.tier_images[tier] = ImageTk.PhotoImage(pil_image)
                else:
                    print(f"找不到圖片: {image_path}")
        except ImportError:
            print("PIL/Pillow 未安裝，無法載入圖片。請執行: pip install Pillow")
        except Exception as e:
            print(f"載入圖片時發生錯誤: {e}")

    def get_tier_image(self, tier):
        if not tier:
            return self.tier_images.get('UNRANKED')
        #if this tier image is none , return UNRANKED image
        return self.tier_images.get(tier, self.tier_images.get('UNRANKED'))

    def setup_ui(self):
        # top status
        self.status_label = tk.Label(self.root, text="載入中...", fg="blue")
        self.status_label.pack(pady=5)
        
        # progress bar
        self.progress = ttk.Progressbar(self.root, mode='indeterminate')
        self.progress.pack(pady=5, fill='x', padx=20)

        # players
        list_frame = tk.Frame(self.root)
        list_frame.pack(pady=10, padx=20, fill='both', expand=True)
        
        canvas = tk.Canvas(list_frame, height=250)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        

        canvas.bind('<Enter>', lambda e: canvas.bind_all("<MouseWheel>", 
                     lambda event: canvas.yview_scroll(int(-1*(event.delta/120)), "units")))
        canvas.bind('<Leave>', lambda e: canvas.unbind_all("<MouseWheel>"))

        # 新增玩家輸入區域
        input_frame = tk.LabelFrame(self.root, text="新增玩家", padx=10, pady=10)
        input_frame.pack(pady=10, padx=20, fill='x')

        # 玩家名稱輸入
        name_frame = tk.Frame(input_frame)
        name_frame.pack(fill='x', pady=2)
        
        tk.Label(name_frame, text="玩家名稱:", width=10, anchor='w').pack(side=tk.LEFT)
        self.player_name_entry = tk.Entry(name_frame, width=25)
        self.player_name_entry.pack(side=tk.LEFT, padx=(5, 0), fill='x', expand=True)
        
        # input 
        tag_frame = tk.Frame(input_frame)
        tag_frame.pack(fill='x', pady=2)
        
        tk.Label(tag_frame, text="標籤:", width=10, anchor='w').pack(side=tk.LEFT)
        self.tag_entry = tk.Entry(tag_frame, width=25)
        self.tag_entry.pack(side=tk.LEFT, padx=(5, 0), fill='x', expand=True)
        
        # note input
        note_frame = tk.Frame(input_frame)
        note_frame.pack(fill='x', pady=2)
        
        tk.Label(note_frame, text="備註:", width=10, anchor='w').pack(side=tk.LEFT)
        self.note_entry = tk.Entry(note_frame, width=25)
        self.note_entry.pack(side=tk.LEFT, padx=(5, 0), fill='x', expand=True)
        
        # hint input
        hint_label = tk.Label(input_frame, text="例如: 玩家名稱 'Faker', 標籤 '3281', 備註 '本尊'", 
                             fg="gray", font=("Arial", 8))
        hint_label.pack(pady=(5, 0))
        
        # enter bind into input 
        self.player_name_entry.bind('<Return>', lambda e: self.add_player_threaded())
        self.tag_entry.bind('<Return>', lambda e: self.add_player_threaded())
        self.note_entry.bind('<Return>', lambda e: self.add_player_threaded())
        
        # tab func
        self.player_name_entry.bind('<Tab>', lambda e: self.tag_entry.focus_set())
        self.tag_entry.bind('<Tab>', lambda e: self.note_entry.focus_set())

        # button region
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)

        # add
        self.add_button = tk.Button(button_frame, text="新增玩家", command=self.add_player_threaded,
                                   bg="#4CAF50", fg="white", font=("Arial", 9))
        self.add_button.pack(side=tk.LEFT, padx=5)

        # delete
        self.delete_button = tk.Button(button_frame, text="刪除選取玩家", command=self.delete_player_threaded,
                                     bg="#f44336", fg="white", font=("Arial", 9))
        self.delete_button.pack(side=tk.LEFT, padx=5)

        # update
        self.update_button = tk.Button(button_frame, text="更新資料", command=self.update_player_data_threaded,
                                     bg="#2196F3", fg="white", font=("Arial", 9))
        self.update_button.pack(side=tk.LEFT, padx=5)
        
        # reload
        self.refresh_button = tk.Button(button_frame, text="重新載入", command=self.fetch_player_data_threaded,
                                      bg="#FF9800", fg="white", font=("Arial", 9))
        self.refresh_button.pack(side=tk.LEFT, padx=5)

    
    def set_loading(self, loading, message="處理中..."):
        #status change
        if loading:
            self.status_label.config(text=message, fg="blue")
            self.progress.start()
            # disabled all of button
            self.add_button.config(state='disabled')
            self.delete_button.config(state='disabled') 
            self.update_button.config(state='disabled')
            self.refresh_button.config(state='disabled')
            self.player_name_entry.config(state='disabled')
            self.tag_entry.config(state='disabled')
            self.note_entry.config(state='disabled')
        else:
            self.progress.stop()
            # active all of button
            self.add_button.config(state='normal')
            self.delete_button.config(state='normal')
            self.update_button.config(state='normal') 
            self.refresh_button.config(state='normal')
            self.player_name_entry.config(state='normal')
            self.tag_entry.config(state='normal')
            self.note_entry.config(state='normal')

    

    def show_success(self, message):
        #status change to success
        self.status_label.config(text=message, fg="green")
        # reset in 3s
        self.root.after(3000, lambda: self.status_label.config(text="就緒", fg="black"))

    def show_error(self, message):
        #status change to error
        self.status_label.config(text=f"錯誤: {message}", fg="red")
        messagebox.showerror("錯誤", message)

    def clear_input_fields(self):
        #clear all of input 
        self.player_name_entry.delete(0, tk.END)
        self.tag_entry.delete(0, tk.END)
        self.note_entry.delete(0, tk.END)
        self.player_name_entry.focus_set()  

    def validate_input(self):
        # vali input 
        player_name = self.player_name_entry.get().strip()
        tag = self.tag_entry.get().strip()
        note = self.note_entry.get().strip()
        
        if not player_name:
            self.show_error("請輸入玩家名稱")
            self.player_name_entry.focus_set()
            return None, None, None
            
        if not tag:
            self.show_error("請輸入標籤")
            self.tag_entry.focus_set()
            return None, None, None
            
        return player_name, tag, note

    def fetch_player_data_threaded(self):
        #api fetch
        self.set_loading(True, "載入玩家資料...")
        
        def background_fetch():
            try:
                a1 = time.time()
                response = requests.get("http://localhost:5000/api/players", timeout=10)
                print(f"api 時間: {time.time() - a1}")
                if response.status_code == 200:
                    data = response.json()
                    self.root.after(0, self.handle_fetch_success, data)
                else:
                    self.root.after(0, self.handle_fetch_error, f"API 回傳錯誤: {response.status_code}")
                    
            except requests.exceptions.ConnectionError:
                self.root.after(0, self.handle_fetch_error, "無法連接到伺服器，請確認後端是否運行")
            except requests.exceptions.Timeout:
                self.root.after(0, self.handle_fetch_error, "請求超時")
            except Exception as e:
                self.root.after(0, self.handle_fetch_error, f"載入失敗: {str(e)}")
        
        threading.Thread(target=background_fetch, daemon=True).start()

    def handle_fetch_success(self, data):
        self.set_loading(False)
        self.display_data(data)
        self.show_success(f"載入完成，共 {len(data)} 個玩家")

    def handle_fetch_error(self, error_msg):
        self.set_loading(False)
        self.show_error(error_msg)

    def display_data(self, data):
        # display data in ui

        #clear old displaying data
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
            
        self.current_data = data
        
        if not data:
            no_data_label = tk.Label(self.scrollable_frame, text="沒有玩家資料", 
                                   font=("Arial", 12), fg="gray")
            no_data_label.pack(pady=20)
            return
        
        
        for i, player in enumerate(data):
            #one by one 
            player_frame = tk.Frame(self.scrollable_frame, relief="ridge", bd=1, padx=10, pady=5)
            player_frame.pack(fill='x', pady=2, padx=5)
            
            player_id = player.get('player_id', 'N/A')
            tier = player.get('tier') if player.get('tier') is not None else 'UNRANKED'
            rank = player.get('rank', '')
            points = player.get('points', 0)
            note = player.get('note', '')
            
            # player region
            main_info_frame = tk.Frame(player_frame)
            main_info_frame.pack(fill='x')
            
            # left for name tag
            left_frame = tk.Frame(main_info_frame)
            left_frame.pack(side='left', fill='x', expand=True)
            
            tag = player.get('tag_line', '')
            player_display_text = f"玩家: {player_id}"
            if tag:
                player_display_text += f" #{tag}"
            
            name_label = tk.Label(left_frame, text=player_display_text, 
                                font=("Arial", 11, "bold"), anchor='w')
            name_label.pack(anchor='w')
            
            # add note under player's name
            if note:
                note_label = tk.Label(left_frame, text=f"({note})", 
                                    font=("Arial", 9), fg="gray", anchor='w')
                note_label.pack(anchor='w', pady=(0, 2))

            # right for tier , image
            rank_frame = tk.Frame(main_info_frame)
            rank_frame.pack(side='right')
            
            rank_text = f"{tier}"
            if rank:
                rank_text += f" {rank}"
            if points is not None:
                rank_text += f" ({points} LP)"
            
            rank_label = tk.Label(rank_frame, text=rank_text, 
                                font=("Arial", 10), anchor='e')
            rank_label.pack(side='left', padx=(0, 5))
            
            # tier image
            tier_image = self.get_tier_image(tier)
            if tier_image:
                image_label = tk.Label(rank_frame, image=tier_image)
                image_label.pack(side='left')
            
            # selected feature for delete
            def on_click(event, index=i):
                self.select_player(index)
                
            player_frame.bind("<Button-1>", on_click)
            main_info_frame.bind("<Button-1>", on_click)
            for child in main_info_frame.winfo_children():
                child.bind("<Button-1>", on_click)
                for grandchild in child.winfo_children():
                    grandchild.bind("<Button-1>", on_click)
    
    def select_player(self, index):
        # reset all of frame's color
        for widget in self.scrollable_frame.winfo_children():
            if isinstance(widget, tk.Frame):
                widget.configure(bg='SystemButtonFace')
        
        # the selected one is highlight
        if index < len(self.scrollable_frame.winfo_children()):
            selected_frame = self.scrollable_frame.winfo_children()[index]
            selected_frame.configure(bg='lightblue')
            
            self.selected_player_index = index

    def update_player_data_threaded(self):
        self.set_loading(True, "更新玩家資料中...")
        
        def background_update():
            try:
                response = requests.put("http://localhost:5000/api/players", timeout=30)
                if response.status_code == 200:
                    self.root.after(0, self.handle_update_success)
                else:
                    self.root.after(0, self.handle_update_error, f"更新失敗: {response.status_code}")
                    
            except requests.exceptions.Timeout:
                self.root.after(0, self.handle_update_error, "更新超時，請稍後再試")
            except Exception as e:
                self.root.after(0, self.handle_update_error, f"更新失敗: {str(e)}")
        
        threading.Thread(target=background_update, daemon=True).start()

    def handle_update_success(self):
        self.show_success("資料更新完成")
        #reloading the newest data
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
                payload = {
                    "player_id": player_name,
                    "tag": tag,
                    "note": note  #describtion
                }
                
                response = requests.post(
                    "http://localhost:5000/api/players", 
                    json=payload, 
                    timeout=15
                )
                
                if response.status_code == 200:
                    self.root.after(0, self.handle_add_success)
                    self.root.after(0, self.update_player_data_threaded)
                    
                else:
                    error_detail = ""
                    try:
                        error_data = response.json()
                        error_detail = error_data.get('message', '')
                    except:
                        pass
                    self.root.after(0, self.handle_add_error, f"新增失敗 ({response.status_code}): {error_detail}")

            except requests.exceptions.Timeout:
                self.root.after(0, self.handle_add_error, "新增超時")
            except Exception as e:
                self.root.after(0, self.handle_add_error, f"新增失敗: {str(e)}")
        
        threading.Thread(target=background_add, daemon=True).start()

    def handle_add_success(self):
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
        
        if not player_id:
            self.show_error("玩家 ID 不正確")
            return

        # check deleting action
        if not messagebox.askyesno("確認刪除", f"確定要刪除玩家 '{player_id}' 嗎？"):
            return

        self.set_loading(True, f"刪除玩家 {player_id}...")
        
        def background_delete():
            try:
                response = requests.delete(
                    f"http://localhost:5000/api/players/{player_id}",
                    timeout=10
                )
                
                if response.status_code == 200:
                    self.root.after(0, self.handle_delete_success, player_id)
                else:
                    self.root.after(0, self.handle_delete_error, f"刪除失敗: {response.status_code}")
                    
            except Exception as e:
                self.root.after(0, self.handle_delete_error, f"刪除失敗: {str(e)}")
        
        threading.Thread(target=background_delete, daemon=True).start()

    def handle_delete_success(self, player_id):
        self.show_success(f"玩家 {player_id} 刪除成功")
        self.selected_player_index = None  # 重置選擇
        self.fetch_player_data_threaded()

    def handle_delete_error(self, error_msg):
        self.set_loading(False)
        self.show_error(error_msg)

    def run(self):
        self.root.mainloop()


if __name__ == '__main__':
    app = LoLPlayerGUI()
    app.run()