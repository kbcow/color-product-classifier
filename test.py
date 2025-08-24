import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from google.cloud import vision
import cv2
import numpy as np
from PIL import Image, ImageTk
import os
import io
from dotenv import load_dotenv
import threading

class ColorProductClassifier:
    def __init__(self, root):
        self.root = root
        self.root.title("컬러별 제품 이미지 분류기")
        self.root.geometry("800x600")
        
        # 환경 변수 로드
        load_dotenv()
        
        # Google Vision API 클라이언트 초기화
        self.setup_vision_client()
        
        # GUI 설정
        self.setup_gui()
        
        self.selected_image_path = None
        
    def setup_vision_client(self):
        """Google Vision API 클라이언트 설정"""
        try:
            # 서비스 계정 키 파일 경로
            key_file_path = "alpine-infinity-470012-m5-7c3f21ff474e.json"
            
            if not os.path.exists(key_file_path):
                messagebox.showerror("오류", f"서비스 계정 키 파일을 찾을 수 없습니다: {key_file_path}")
                return
            
            # 서비스 계정 키를 사용해서 클라이언트 생성
            from google.cloud.vision import ImageAnnotatorClient
            from google.oauth2 import service_account
            
            # 서비스 계정 키 파일로 인증
            credentials = service_account.Credentials.from_service_account_file(key_file_path)
            self.client = ImageAnnotatorClient(credentials=credentials)
            
            self.log_message("Google Vision API 클라이언트가 성공적으로 설정되었습니다.")
            
        except Exception as e:
            messagebox.showerror("API 설정 오류", f"Google Vision API 설정에 실패했습니다: {str(e)}")
    
    def setup_gui(self):
        """GUI 인터페이스 설정"""
        # 메인 프레임
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 제목
        title_label = ttk.Label(main_frame, text="컬러별 제품 이미지 분류기", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=10)
        
        # 파일 선택 프레임
        file_frame = ttk.LabelFrame(main_frame, text="이미지 파일 선택", padding="5")
        file_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        self.file_path_var = tk.StringVar()
        ttk.Entry(file_frame, textvariable=self.file_path_var, width=60, state="readonly").grid(row=0, column=0, padx=5)
        ttk.Button(file_frame, text="파일 선택", command=self.select_file).grid(row=0, column=1, padx=5)
        
        # 이미지 미리보기 프레임
        preview_frame = ttk.LabelFrame(main_frame, text="이미지 미리보기", padding="5")
        preview_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        self.preview_label = ttk.Label(preview_frame, text="이미지를 선택해주세요")
        self.preview_label.grid(row=0, column=0)
        
        # 설정 프레임
        settings_frame = ttk.LabelFrame(main_frame, text="설정", padding="5")
        settings_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(settings_frame, text="저장 폴더:").grid(row=0, column=0, sticky=tk.W)
        self.output_dir_var = tk.StringVar(value="extracted_products")
        ttk.Entry(settings_frame, textvariable=self.output_dir_var, width=40).grid(row=0, column=1, padx=5)
        
        ttk.Label(settings_frame, text="최소 객체 크기:").grid(row=1, column=0, sticky=tk.W)
        self.min_size_var = tk.IntVar(value=50)
        ttk.Entry(settings_frame, textvariable=self.min_size_var, width=10).grid(row=1, column=1, padx=5, sticky=tk.W)
        
        # 처리 버튼
        self.process_btn = ttk.Button(main_frame, text="이미지 분류 시작", command=self.start_processing)
        self.process_btn.grid(row=4, column=0, columnspan=2, pady=20)
        
        # 진행상황 바
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # 결과 텍스트
        result_frame = ttk.LabelFrame(main_frame, text="처리 결과", padding="5")
        result_frame.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        self.result_text = tk.Text(result_frame, height=10, width=70)
        scrollbar = ttk.Scrollbar(result_frame, orient="vertical", command=self.result_text.yview)
        self.result_text.configure(yscrollcommand=scrollbar.set)
        
        self.result_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # 그리드 가중치 설정
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)
    
    def select_file(self):
        """이미지 파일 선택"""
        file_path = filedialog.askopenfilename(
            title="이미지 파일 선택",
            filetypes=[
                ("이미지 파일", "*.jpg *.jpeg *.png *.bmp *.tiff"),
                ("모든 파일", "*.*")
            ]
        )
        
        if file_path:
            self.selected_image_path = file_path
            self.file_path_var.set(file_path)
            self.show_preview(file_path)
    
    def show_preview(self, image_path):
        """이미지 미리보기 표시"""
        try:
            # 이미지 로드 및 리사이즈
            image = Image.open(image_path)
            image.thumbnail((400, 300), Image.Resampling.LANCZOS)
            
            # Tkinter에서 사용할 수 있도록 변환
            photo = ImageTk.PhotoImage(image)
            
            self.preview_label.configure(image=photo, text="")
            self.preview_label.image = photo  # 참조 유지
            
        except Exception as e:
            self.preview_label.configure(text=f"미리보기 오류: {str(e)}")
    
    def start_processing(self):
        """이미지 분류 처리 시작"""
        if not self.selected_image_path:
            messagebox.showwarning("경고", "이미지 파일을 선택해주세요")
            return
        
        # 별도 스레드에서 처리
        self.process_btn.configure(state="disabled")
        self.progress.start()
        
        thread = threading.Thread(target=self.process_image)
        thread.daemon = True
        thread.start()
    
    def process_image(self):
        """이미지 분류 처리"""
        try:
            self.log_message("이미지 분석을 시작합니다...")
            
            # Google Vision API로 객체 감지
            api_result = self.analyze_with_vision_api(self.selected_image_path)
            
            # 결과 파싱
            objects = api_result.get('localizedObjectAnnotations', [])
            texts = api_result.get('textAnnotations', [])
            
            self.log_message(f"감지된 객체 수: {len(objects)}")
            
            # 컬러별 제품 추출
            color_products = self.extract_color_products(self.selected_image_path, objects)
            
            # 결과 저장
            output_dir = self.output_dir_var.get()
            self.save_color_products(color_products, output_dir)
            
            # 결과 요약
            total_products = sum(len(products) for products in color_products.values())
            self.log_message(f"\n=== 분류 완료 ===")
            self.log_message(f"총 {total_products}개 제품을 {len(color_products)}개 색상으로 분류했습니다.")
            
            for color, products in color_products.items():
                self.log_message(f"- {color}: {len(products)}개")
            
            self.log_message(f"\n저장 위치: {os.path.abspath(output_dir)}")
            
        except Exception as e:
            self.log_message(f"오류 발생: {str(e)}")
        
        finally:
            self.root.after(0, self.processing_complete)
    
    def analyze_with_vision_api(self, image_path):
        """Google Vision API로 이미지 분석"""
        try:
            # 이미지 파일 읽기
            with open(image_path, 'rb') as image_file:
                content = image_file.read()
            
            # Vision API 클라이언트로 이미지 분석
            image = vision.Image(content=content)
            
            # 객체 감지 및 텍스트 감지 요청
            object_response = self.client.object_localization(image=image)
            text_response = self.client.text_detection(image=image)
            
            # 결과 구성
            result = {
                'localizedObjectAnnotations': [],
                'textAnnotations': []
            }
            
            # 객체 감지 결과
            if object_response.localized_object_annotations:
                for obj in object_response.localized_object_annotations:
                    result['localizedObjectAnnotations'].append({
                        'name': obj.name,
                        'score': obj.score,
                        'boundingPoly': {
                            'normalizedVertices': [
                                {'x': vertex.x, 'y': vertex.y} 
                                for vertex in obj.bounding_poly.normalized_vertices
                            ]
                        }
                    })
            
            # 텍스트 감지 결과
            if text_response.text_annotations:
                for text in text_response.text_annotations:
                    result['textAnnotations'].append({
                        'description': text.description,
                        'boundingPoly': {
                            'normalizedVertices': [
                                {'x': vertex.x, 'y': vertex.y} 
                                for vertex in text.bounding_poly.normalized_vertices
                            ]
                        }
                    })
            
            return result
            
        except Exception as e:
            raise Exception(f"Vision API 분석 실패: {str(e)}")
    
    def extract_color_products(self, image_path, objects):
        """컬러별 제품 영역 추출"""
        img = cv2.imread(image_path)
        height, width = img.shape[:2]
        
        color_products = {}
        
        for i, obj in enumerate(objects):
            name = obj.get('name', 'unknown')
            score = obj.get('score', 0)
            
            self.log_message(f"객체 {i+1}: {name} (신뢰도: {score:.2f})")
            
            # 바운딩 박스 좌표 변환
            bbox = obj.get('boundingPoly', {}).get('normalizedVertices', [])
            if len(bbox) < 4:
                continue
                
            x1 = max(0, int(bbox[0].get('x', 0) * width))
            y1 = max(0, int(bbox[0].get('y', 0) * height))
            x2 = min(width, int(bbox[2].get('x', 1) * width))
            y2 = min(height, int(bbox[2].get('y', 1) * height))
            
            # 최소 크기 필터
            min_size = self.min_size_var.get()
            if (x2 - x1) < min_size or (y2 - y1) < min_size:
                continue
            
            # 제품 영역 자르기
            product_region = img[y1:y2, x1:x2]
            
            if product_region.size == 0:
                continue
            
            # 해당 영역의 주요 색상 분석
            dominant_color = self.get_dominant_color(product_region)
            color_name = self.classify_color(dominant_color)
            
            if color_name not in color_products:
                color_products[color_name] = []
            
            color_products[color_name].append({
                'image': product_region,
                'bbox': (x1, y1, x2, y2),
                'confidence': score,
                'object_name': name
            })
        
        return color_products
    
    def get_dominant_color(self, image_region):
        """이미지 영역의 주요 색상 추출"""
        try:
            # 이미지를 HSV로 변환
            hsv = cv2.cvtColor(image_region, cv2.COLOR_BGR2HSV)
            
            # 마스크를 사용해 배경 제거 (흰색 배경 제거)
            lower_white = np.array([0, 0, 200])
            upper_white = np.array([180, 30, 255])
            mask = cv2.bitwise_not(cv2.inRange(hsv, lower_white, upper_white))
            
            # 마스크가 적용된 영역의 히스토그램 계산
            hist = cv2.calcHist([hsv], [0], mask, [180], [0, 180])
            
            # 가장 많이 나타나는 색상 찾기
            dominant_hue = np.argmax(hist)
            
            return dominant_hue
        except:
            return 0
    
    def classify_color(self, hue_value):
        """HSV Hue 값으로 색상 분류"""
        color_ranges = {
            'blue': (100, 130),      # 파란색
            'purple': (130, 160),    # 보라색  
            'red': (160, 180),       # 빨간색 (상위)
            'red2': (0, 10),         # 빨간색 (하위)
            'orange': (10, 25),      # 주황색
            'yellow': (25, 35),      # 노란색
            'green': (35, 85),       # 초록색
            'cyan': (85, 100),       # 청록색
        }
        
        for color_name, (min_hue, max_hue) in color_ranges.items():
            if min_hue <= hue_value <= max_hue:
                return color_name.replace('2', '')  # red2 -> red
        
        return 'other'
    
    def save_color_products(self, color_products, output_dir):
        """컬러별 제품 이미지 저장"""
        os.makedirs(output_dir, exist_ok=True)
        
        for color_name, products in color_products.items():
            if not products:
                continue
                
            color_dir = os.path.join(output_dir, color_name)
            os.makedirs(color_dir, exist_ok=True)
            
            for i, product in enumerate(products):
                filename = f"{color_name}_{i+1}_{product['object_name']}.jpg"
                filepath = os.path.join(color_dir, filename)
                
                success = cv2.imwrite(filepath, product['image'])
                if success:
                    self.log_message(f"저장: {filepath}")
                else:
                    self.log_message(f"저장 실패: {filepath}")
    
    def log_message(self, message):
        """결과 텍스트에 메시지 추가"""
        def update_text():
            self.result_text.insert(tk.END, message + "\n")
            self.result_text.see(tk.END)
        
        self.root.after(0, update_text)
    
    def processing_complete(self):
        """처리 완료 후 UI 복원"""
        self.progress.stop()
        self.process_btn.configure(state="normal")
        messagebox.showinfo("완료", "이미지 분류가 완료되었습니다!")

if __name__ == "__main__":
    root = tk.Tk()
    app = ColorProductClassifier(root)
    root.mainloop()