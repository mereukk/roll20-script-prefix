# -*- coding: utf-8 -*-
"""
스크립트 접두사 추가 프로그램 v3.0
Treeview 기반 - 대용량 지원
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json


class ScriptPrefixApp:
    def __init__(self, root):
        self.root = root
        self.root.title("스크립트 접두사 추가기 v3.0")
        self.root.geometry("950x700")
        self.root.minsize(800, 500)
        
        self.font_family = self.get_available_font()
        
        self.colors = {
            'bg_dark': '#f5f5f0',
            'bg_medium': '#ffffff',
            'bg_light': '#fafaf8',
            'bg_selected': '#e8f4ea',
            'accent': '#6b8e7d',
            'success': '#7d9b85',
            'warning': '#c9a66b',
            'text_primary': '#4a4a45',
            'text_secondary': '#8a8a82',
            'text_bright': '#ffffff',
        }
        
        self.root.configure(bg=self.colors['bg_dark'])
        
        self.is_mastering_mode = False
        self.line_data = []
        self.last_selected_index = None
        self.bgm_list = []
        self.editing_item = None
        
        self.setup_styles()
        self.create_widgets()
    
    def get_available_font(self):
        import tkinter.font as tkfont
        available_fonts = list(tkfont.families())
        for font in ['나눔고딕', 'NanumGothic', '맑은 고딕', 'Malgun Gothic']:
            if font in available_fonts:
                return font
        return 'Malgun Gothic'
    
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Treeview',
                       background=self.colors['bg_medium'],
                       foreground=self.colors['text_primary'],
                       fieldbackground=self.colors['bg_medium'],
                       font=(self.font_family, 10),
                       rowheight=30)
        
        style.configure('Treeview.Heading',
                       background=self.colors['bg_dark'],
                       foreground=self.colors['text_primary'],
                       font=(self.font_family, 10, 'bold'))
        
        style.map('Treeview',
                 background=[('selected', self.colors['bg_selected'])],
                 foreground=[('selected', self.colors['text_primary'])])
    
    def create_widgets(self):
        self.create_toolbar()
        self.create_quick_copy_buttons()
        self.create_convert_area()
        self.create_content_area()
        self.create_edit_panel()
        self.create_status_bar()
    
    def create_toolbar(self):
        toolbar = tk.Frame(self.root, bg=self.colors['bg_dark'])
        toolbar.pack(fill=tk.X, padx=20, pady=(20, 10))
        
        left_frame = tk.Frame(toolbar, bg=self.colors['bg_dark'])
        left_frame.pack(side=tk.LEFT)
        
        self.mode_btn = tk.Button(
            left_frame, text="🎮 마스터링",
            font=(self.font_family, 10, 'bold'),
            bg=self.colors['accent'], fg=self.colors['text_bright'],
            relief='flat', padx=15, pady=8, cursor='hand2',
            command=self.toggle_mode
        )
        self.mode_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.convert_btn = tk.Button(
            left_frame, text="🔄 변환",
            font=(self.font_family, 10, 'bold'),
            bg=self.colors['success'], fg=self.colors['text_bright'],
            relief='flat', padx=15, pady=8, cursor='hand2',
            command=self.show_convert_dialog
        )
        self.convert_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.save_btn = tk.Button(
            left_frame, text="💾 저장",
            font=(self.font_family, 10, 'bold'),
            bg=self.colors['warning'], fg=self.colors['text_bright'],
            relief='flat', padx=15, pady=8, cursor='hand2',
            command=self.save_file
        )
        self.save_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.load_btn = tk.Button(
            left_frame, text="📂 불러오기",
            font=(self.font_family, 10, 'bold'),
            bg='#8b7355', fg=self.colors['text_bright'],
            relief='flat', padx=15, pady=8, cursor='hand2',
            command=self.load_file
        )
        self.load_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.bgm_btn = tk.Button(
            left_frame, text="🎵 BGM",
            font=(self.font_family, 10, 'bold'),
            bg='#9b59b6', fg=self.colors['text_bright'],
            relief='flat', padx=15, pady=8, cursor='hand2',
            command=self.open_bgm_window
        )
        self.bgm_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        right_frame = tk.Frame(toolbar, bg=self.colors['bg_dark'])
        right_frame.pack(side=tk.RIGHT)
        
        self.add_btn = tk.Button(
            right_frame, text="➕ 줄 추가",
            font=(self.font_family, 10),
            bg=self.colors['bg_medium'], fg=self.colors['text_primary'],
            relief='flat', padx=10, pady=8, cursor='hand2',
            command=self.add_line
        )
        self.add_btn.pack(side=tk.RIGHT)
    
    def create_quick_copy_buttons(self):
        quick_frame = tk.Frame(self.root, bg=self.colors['bg_dark'])
        quick_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        label = tk.Label(quick_frame, text="빠른 복사:",
                        font=(self.font_family, 9),
                        bg=self.colors['bg_dark'], fg=self.colors['text_secondary'])
        label.pack(side=tk.LEFT, padx=(0, 10))
        
        for text in ["/desc ", "/emas "]:
            btn = tk.Button(quick_frame, text=text.strip(),
                           font=(self.font_family, 9, 'bold'),
                           bg=self.colors['bg_medium'], fg=self.colors['text_primary'],
                           relief='flat', padx=12, pady=5, cursor='hand2',
                           command=lambda t=text: self.quick_copy(t))
            btn.pack(side=tk.LEFT, padx=(0, 5))
    
    def quick_copy(self, text):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.update_status(f"📋 복사됨: {text.strip()}")
    
    def create_convert_area(self):
        self.convert_frame = tk.Frame(self.root, bg=self.colors['bg_medium'])
        
        label = tk.Label(self.convert_frame,
                        text="텍스트를 붙여넣고 적용 버튼을 누르세요:",
                        font=(self.font_family, 10),
                        bg=self.colors['bg_medium'], fg=self.colors['text_primary'])
        label.pack(anchor='w', padx=15, pady=(15, 5))
        
        self.convert_text = tk.Text(self.convert_frame,
                                   font=(self.font_family, 11), height=6,
                                   bg=self.colors['bg_light'], fg=self.colors['text_primary'],
                                   relief='flat', padx=10, pady=10)
        self.convert_text.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        btn_frame = tk.Frame(self.convert_frame, bg=self.colors['bg_medium'])
        btn_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        apply_btn = tk.Button(btn_frame, text="✅ 적용",
                             font=(self.font_family, 10),
                             bg=self.colors['accent'], fg=self.colors['text_bright'],
                             relief='flat', padx=15, pady=5,
                             command=self.apply_convert)
        apply_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        cancel_btn = tk.Button(btn_frame, text="❌ 취소",
                              font=(self.font_family, 10),
                              bg=self.colors['bg_light'], fg=self.colors['text_primary'],
                              relief='flat', padx=15, pady=5,
                              command=self.hide_convert_area)
        cancel_btn.pack(side=tk.LEFT)
    
    def create_content_area(self):
        container = tk.Frame(self.root, bg=self.colors['bg_dark'])
        container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Treeview
        columns = ('type', 'name', 'text')
        self.tree = ttk.Treeview(container, columns=columns, show='headings', selectmode='extended')
        
        self.tree.heading('type', text='타입')
        self.tree.heading('name', text='이름')
        self.tree.heading('text', text='내용')
        
        self.tree.column('type', width=60, minwidth=60, stretch=False)
        self.tree.column('name', width=100, minwidth=80, stretch=False)
        self.tree.column('text', width=600, minwidth=200, stretch=True)
        
        # 스크롤바
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 이벤트
        self.tree.bind('<Double-1>', self.on_double_click)
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        self.tree.bind('<Delete>', self.on_delete_key)
        self.tree.bind('<Return>', self.on_enter_key)
    
    def create_edit_panel(self):
        self.edit_frame = tk.Frame(self.root, bg=self.colors['bg_medium'])
        
        # 타입 선택
        type_frame = tk.Frame(self.edit_frame, bg=self.colors['bg_medium'])
        type_frame.pack(fill=tk.X, padx=15, pady=(15, 5))
        
        tk.Label(type_frame, text="타입:", font=(self.font_family, 10),
                bg=self.colors['bg_medium'], fg=self.colors['text_primary']).pack(side=tk.LEFT)
        
        self.edit_type = ttk.Combobox(type_frame, values=["desc", "emas", "as", "w", "memo"],
                                      width=8, state="readonly")
        self.edit_type.set("desc")
        self.edit_type.pack(side=tk.LEFT, padx=(5, 20))
        self.edit_type.bind("<<ComboboxSelected>>", self.on_type_change)
        
        tk.Label(type_frame, text="이름:", font=(self.font_family, 10),
                bg=self.colors['bg_medium'], fg=self.colors['text_primary']).pack(side=tk.LEFT)
        
        self.edit_name = tk.Entry(type_frame, font=(self.font_family, 10), width=15,
                                 bg=self.colors['bg_light'], fg=self.colors['text_primary'], relief='flat')
        self.edit_name.pack(side=tk.LEFT, padx=(5, 0))
        
        # 내용 입력
        content_frame = tk.Frame(self.edit_frame, bg=self.colors['bg_medium'])
        content_frame.pack(fill=tk.X, padx=15, pady=(5, 10))
        
        tk.Label(content_frame, text="내용:", font=(self.font_family, 10),
                bg=self.colors['bg_medium'], fg=self.colors['text_primary']).pack(side=tk.LEFT)
        
        self.edit_text = tk.Entry(content_frame, font=(self.font_family, 11),
                                 bg=self.colors['bg_light'], fg=self.colors['text_primary'], relief='flat')
        self.edit_text.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0), ipady=5)
        
        # 메모 입력 (숨김)
        self.memo_frame = tk.Frame(self.edit_frame, bg=self.colors['bg_medium'])
        
        tk.Label(self.memo_frame, text="메모:", font=(self.font_family, 10),
                bg=self.colors['bg_medium'], fg=self.colors['text_primary']).pack(anchor='w', padx=15)
        
        self.edit_memo = tk.Text(self.memo_frame, font=(self.font_family, 10), height=3,
                                bg=self.colors['bg_light'], fg=self.colors['text_primary'], relief='flat')
        self.edit_memo.pack(fill=tk.X, padx=15, pady=(5, 10))
        
        # 버튼
        btn_frame = tk.Frame(self.edit_frame, bg=self.colors['bg_medium'])
        btn_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        save_btn = tk.Button(btn_frame, text="💾 저장",
                            font=(self.font_family, 10),
                            bg=self.colors['accent'], fg=self.colors['text_bright'],
                            relief='flat', padx=15, pady=5,
                            command=self.save_edit)
        save_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        cancel_btn = tk.Button(btn_frame, text="❌ 취소",
                              font=(self.font_family, 10),
                              bg=self.colors['bg_light'], fg=self.colors['text_primary'],
                              relief='flat', padx=15, pady=5,
                              command=self.cancel_edit)
        cancel_btn.pack(side=tk.LEFT)
    
    def create_status_bar(self):
        status_frame = tk.Frame(self.root, bg=self.colors['bg_dark'])
        status_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        self.status_label = tk.Label(status_frame,
                                    text="💡 수정 모드 - 더블클릭으로 편집",
                                    font=(self.font_family, 9),
                                    bg=self.colors['bg_dark'], fg=self.colors['text_secondary'])
        self.status_label.pack(side=tk.LEFT)
        
        self.count_label = tk.Label(status_frame, text="0줄",
                                   font=(self.font_family, 9),
                                   bg=self.colors['bg_dark'], fg=self.colors['text_secondary'])
        self.count_label.pack(side=tk.RIGHT)
    
    def on_type_change(self, event=None):
        type_val = self.edit_type.get()
        if type_val == "memo":
            self.edit_text.pack_forget()
            self.memo_frame.pack(fill=tk.X, after=self.edit_frame.winfo_children()[1])
        else:
            self.memo_frame.pack_forget()
            self.edit_text.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0), ipady=5)
        
        if type_val in ["as", "w"]:
            self.edit_name.config(state='normal')
        else:
            self.edit_name.delete(0, tk.END)
            self.edit_name.config(state='disabled')
    
    def refresh_tree(self):
        self.tree.delete(*self.tree.get_children())
        for i, data in enumerate(self.line_data):
            type_val = data.get('type', 'desc')
            name = data.get('name', '')
            text = data.get('text', '')
            memo = data.get('memo', '')
            
            display_text = memo.replace('\n', ' ')[:100] if type_val == 'memo' else text
            self.tree.insert('', 'end', iid=str(i), values=(type_val, name, display_text))
        
        self.count_label.config(text=f"{len(self.line_data)}줄")
    
    def on_double_click(self, event):
        if self.is_mastering_mode:
            return
        
        item = self.tree.identify_row(event.y)
        if item:
            self.start_edit(int(item))
    
    def on_select(self, event):
        if self.is_mastering_mode:
            self.copy_selected()
    
    def on_delete_key(self, event):
        if not self.is_mastering_mode:
            selected = self.tree.selection()
            if selected:
                indices = sorted([int(i) for i in selected], reverse=True)
                for idx in indices:
                    self.line_data.pop(idx)
                self.refresh_tree()
    
    def on_enter_key(self, event):
        if not self.is_mastering_mode:
            selected = self.tree.selection()
            if selected:
                idx = int(selected[-1])
                self.line_data.insert(idx + 1, {
                    'type': 'desc', 'name': '', 'text': '', 'memo': ''
                })
                self.refresh_tree()
                self.tree.selection_set(str(idx + 1))
                self.start_edit(idx + 1)
    
    def start_edit(self, index):
        if index < 0 or index >= len(self.line_data):
            return
        
        self.editing_item = index
        data = self.line_data[index]
        
        self.edit_type.set(data.get('type', 'desc'))
        self.edit_name.config(state='normal')
        self.edit_name.delete(0, tk.END)
        self.edit_name.insert(0, data.get('name', ''))
        self.edit_text.delete(0, tk.END)
        self.edit_text.insert(0, data.get('text', ''))
        self.edit_memo.delete("1.0", tk.END)
        self.edit_memo.insert("1.0", data.get('memo', ''))
        
        self.on_type_change()
        self.edit_frame.pack(fill=tk.X, padx=20, pady=(0, 10), before=self.root.winfo_children()[-1])
        
        if self.edit_type.get() == "memo":
            self.edit_memo.focus_set()
        else:
            self.edit_text.focus_set()
    
    def save_edit(self):
        if self.editing_item is None:
            return
        
        type_val = self.edit_type.get()
        self.line_data[self.editing_item] = {
            'type': type_val,
            'name': self.edit_name.get() if type_val in ['as', 'w'] else '',
            'text': self.edit_text.get(),
            'memo': self.edit_memo.get("1.0", tk.END).strip()
        }
        
        self.refresh_tree()
        self.cancel_edit()
        self.tree.selection_set(str(self.editing_item))
    
    def cancel_edit(self):
        self.editing_item = None
        self.edit_frame.pack_forget()
    
    def toggle_mode(self):
        self.cancel_edit()
        self.is_mastering_mode = not self.is_mastering_mode
        
        if self.is_mastering_mode:
            self.mode_btn.config(text="✏️ 수정", bg=self.colors['warning'])
            self.status_label.config(text="🎮 마스터링 모드 - 클릭하면 복사됩니다")
            self.add_btn.pack_forget()
        else:
            self.mode_btn.config(text="🎮 마스터링", bg=self.colors['accent'])
            self.status_label.config(text="💡 수정 모드 - 더블클릭으로 편집")
            self.add_btn.pack(side=tk.RIGHT)
    
    def copy_selected(self):
        selected = self.tree.selection()
        if not selected:
            return
        
        indices = [int(i) for i in selected]
        multi_line = len(indices) > 1
        output_lines = []
        
        for idx in indices:
            data = self.line_data[idx]
            type_val = data.get('type', 'desc')
            name = data.get('name', '')
            text = data.get('text', '')
            memo = data.get('memo', '')
            
            if type_val == "memo":
                output_lines.append(memo.replace('\n', '<BR>'))
            else:
                prefix = "!... " if multi_line else ""
                if type_val == "desc":
                    output_lines.append(f"{prefix}/desc {text}")
                elif type_val == "emas":
                    output_lines.append(f'{prefix}/emas "{text}"')
                elif type_val == "as":
                    output_lines.append(f'{prefix}/as "{name}" {text}')
                elif type_val == "w":
                    output_lines.append(f'{prefix}/w "{name}" {text}')
        
        result = '\n'.join(output_lines)
        self.root.clipboard_clear()
        self.root.clipboard_append(result)
        self.update_status(f"📋 {len(indices)}줄이 복사되었습니다")
    
    def show_convert_dialog(self):
        self.convert_frame.pack(fill=tk.X, padx=20, pady=(0, 10), after=self.root.winfo_children()[1])
        self.convert_text.focus_set()
    
    def hide_convert_area(self):
        self.convert_frame.pack_forget()
        self.convert_text.delete("1.0", tk.END)
    
    def split_by_punctuation(self, text):
        result = []
        in_quotes = False
        i = 0
        open_quotes = ['"', '\u201c', '\uff02']
        close_quotes = ['"', '\u201d', '\uff02']
        
        while i < len(text):
            char = text[i]
            
            if not in_quotes and char in open_quotes:
                result.append(char)
                in_quotes = True
                i += 1
                continue
            
            if in_quotes and char in close_quotes:
                result.append(char)
                in_quotes = False
                if i + 1 < len(text) and text[i + 1] == ' ':
                    i += 1
                    result.append(' ')
                if i + 1 < len(text) and text[i + 1] != '\n':
                    result.append('\n')
                i += 1
                continue
            
            if not in_quotes and char in ',.…!?':
                result.append(char)
                if i + 1 < len(text) and text[i + 1] == ' ':
                    i += 1
                    result.append(' ')
                if i + 1 < len(text) and text[i + 1] != '\n':
                    result.append('\n')
                i += 1
                continue
            
            result.append(char)
            i += 1
        
        return ''.join(result)
    
    def apply_convert(self):
        text = self.convert_text.get("1.0", tk.END).strip()
        if not text:
            return
        
        processed = self.split_by_punctuation(text)
        lines = [l.strip() for l in processed.split('\n') if l.strip()]
        
        self.line_data = []
        for line_text in lines:
            self.line_data.append({
                'type': 'desc', 'name': '', 'text': line_text, 'memo': ''
            })
        
        self.hide_convert_area()
        self.refresh_tree()
        self.update_status(f"✅ {len(lines)}줄이 추가되었습니다")
    
    def add_line(self):
        self.line_data.append({
            'type': 'desc', 'name': '', 'text': '', 'memo': ''
        })
        self.refresh_tree()
        last_idx = len(self.line_data) - 1
        self.tree.selection_set(str(last_idx))
        self.tree.see(str(last_idx))
        self.start_edit(last_idx)
    
    def save_file(self):
        if not self.line_data and not self.bgm_list:
            messagebox.showwarning("경고", "저장할 내용이 없습니다.")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON 파일", "*.json"), ("텍스트 파일", "*.txt")],
            title="저장"
        )
        
        if not file_path:
            return
        
        if file_path.endswith('.json'):
            save_data = {'script': self.line_data, 'bgm': self.bgm_list}
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
        else:
            with open(file_path, 'w', encoding='utf-8') as f:
                for data in self.line_data:
                    type_val = data.get('type', 'desc')
                    name = data.get('name', '')
                    text = data.get('text', '')
                    memo = data.get('memo', '')
                    
                    if type_val == "memo":
                        f.write(memo.replace('\n', '<BR>') + '\n')
                    else:
                        prefix = "!... "
                        if type_val == "desc":
                            f.write(f"{prefix}/desc {text}\n")
                        elif type_val == "emas":
                            f.write(f'{prefix}/emas "{text}"\n')
                        elif type_val == "as":
                            f.write(f'{prefix}/as "{name}" {text}\n')
                        elif type_val == "w":
                            f.write(f'{prefix}/w "{name}" {text}\n')
        
        self.update_status(f"💾 저장 완료: {file_path}")
    
    def load_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("JSON 파일", "*.json"), ("모든 파일", "*.*")],
            title="불러오기"
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if isinstance(data, dict) and 'script' in data:
                script_data = data.get('script', [])
                self.bgm_list = data.get('bgm', [])
            else:
                script_data = data
                self.bgm_list = []
            
            self.line_data = []
            for item in script_data:
                self.line_data.append({
                    'type': item.get('type', 'desc'),
                    'name': item.get('name', ''),
                    'text': item.get('text', ''),
                    'memo': item.get('memo', '')
                })
            
            self.refresh_tree()
            
            msg = f"📂 불러오기 완료: 스크립트 {len(self.line_data)}줄"
            if self.bgm_list:
                msg += f", BGM {len(self.bgm_list)}개"
            self.update_status(msg)
            
        except json.JSONDecodeError:
            messagebox.showerror("오류", "JSON 파일 형식이 올바르지 않습니다.")
        except Exception as e:
            messagebox.showerror("오류", f"파일을 불러올 수 없습니다: {str(e)}")
    
    def open_bgm_window(self):
        bgm_window = tk.Toplevel(self.root)
        bgm_window.title("🎵 BGM 관리")
        bgm_window.geometry("500x500")
        bgm_window.configure(bg=self.colors['bg_dark'])
        
        add_frame = tk.Frame(bgm_window, bg=self.colors['bg_medium'])
        add_frame.pack(fill=tk.X, padx=15, pady=15)
        
        tk.Label(add_frame, text="이름:", font=(self.font_family, 10),
                bg=self.colors['bg_medium'], fg=self.colors['text_primary']).grid(row=0, column=0, padx=(10, 5), pady=10)
        
        name_entry = tk.Entry(add_frame, font=(self.font_family, 10), width=15,
                             bg=self.colors['bg_light'], fg=self.colors['text_primary'], relief='flat')
        name_entry.grid(row=0, column=1, padx=(0, 10), pady=10)
        
        tk.Label(add_frame, text="URL:", font=(self.font_family, 10),
                bg=self.colors['bg_medium'], fg=self.colors['text_primary']).grid(row=0, column=2, padx=(10, 5), pady=10)
        
        url_entry = tk.Entry(add_frame, font=(self.font_family, 10), width=25,
                            bg=self.colors['bg_light'], fg=self.colors['text_primary'], relief='flat')
        url_entry.grid(row=0, column=3, padx=(0, 10), pady=10)
        
        def add_bgm():
            name = name_entry.get().strip()
            url = url_entry.get().strip()
            if name and url:
                self.bgm_list.append({'name': name, 'url': url})
                refresh_list()
                name_entry.delete(0, tk.END)
                url_entry.delete(0, tk.END)
        
        tk.Button(add_frame, text="➕", font=(self.font_family, 10, 'bold'),
                 bg=self.colors['accent'], fg=self.colors['text_bright'],
                 relief='flat', padx=10, pady=5, command=add_bgm).grid(row=0, column=4, padx=10)
        
        list_frame = tk.Frame(bgm_window, bg=self.colors['bg_dark'])
        list_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 10))
        
        canvas = tk.Canvas(list_frame, bg=self.colors['bg_dark'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
        scrollable = tk.Frame(canvas, bg=self.colors['bg_dark'])
        
        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas_window = canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind('<Configure>', lambda e: canvas.itemconfig(canvas_window, width=e.width))
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        def refresh_list():
            for widget in scrollable.winfo_children():
                widget.destroy()
            
            for i, bgm in enumerate(self.bgm_list):
                item_frame = tk.Frame(scrollable, bg=self.colors['bg_medium'])
                item_frame.pack(fill=tk.X, padx=5, pady=2)
                
                def copy_url(url=bgm['url'], name=bgm['name']):
                    self.root.clipboard_clear()
                    self.root.clipboard_append(url)
                    self.update_status(f"📋 복사됨: {name}")
                
                tk.Button(item_frame, text=f"🎵 {bgm['name']}", 
                         font=(self.font_family, 10, 'bold'),
                         bg=self.colors['bg_medium'], fg=self.colors['text_primary'],
                         relief='flat', anchor='w', cursor='hand2',
                         command=copy_url).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, pady=5)
                
                def delete_bgm(index=i):
                    self.bgm_list.pop(index)
                    refresh_list()
                
                tk.Button(item_frame, text="×", font=(self.font_family, 10),
                         bg=self.colors['bg_medium'], fg=self.colors['text_secondary'],
                         relief='flat', width=2, command=delete_bgm).pack(side=tk.RIGHT, padx=5)
        
        bottom_frame = tk.Frame(bgm_window, bg=self.colors['bg_dark'])
        bottom_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        def save_bgm():
            path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")])
            if path:
                with open(path, 'w', encoding='utf-8') as f:
                    json.dump(self.bgm_list, f, ensure_ascii=False, indent=2)
                self.update_status("💾 BGM 저장 완료")
        
        def load_bgm():
            path = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
            if path:
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        self.bgm_list = json.load(f)
                    refresh_list()
                    self.update_status("📂 BGM 불러오기 완료")
                except:
                    messagebox.showerror("오류", "파일을 불러올 수 없습니다.")
        
        tk.Button(bottom_frame, text="💾 저장", font=(self.font_family, 9, 'bold'),
                 bg=self.colors['warning'], fg=self.colors['text_bright'],
                 relief='flat', padx=15, pady=5, command=save_bgm).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(bottom_frame, text="📂 불러오기", font=(self.font_family, 9, 'bold'),
                 bg='#8b7355', fg=self.colors['text_bright'],
                 relief='flat', padx=15, pady=5, command=load_bgm).pack(side=tk.LEFT)
        
        refresh_list()
    
    def update_status(self, message):
        self.status_label.config(text=message)
        self.root.after(3000, self.restore_status)
    
    def restore_status(self):
        if self.is_mastering_mode:
            self.status_label.config(text="🎮 마스터링 모드 - 클릭하면 복사됩니다")
        else:
            self.status_label.config(text="💡 수정 모드 - 더블클릭으로 편집")


def main():
    root = tk.Tk()
    app = ScriptPrefixApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
