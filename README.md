# Color Product Classifier

컬러별 제품 이미지 분류기 - Google Vision API를 활용한 AI 기반 이미지 분석 및 색상별 제품 분류 애플리케이션

## 🚀 주요 기능

- **Google Vision API 통합**: 객체 감지 및 텍스트 인식을 통한 정확한 제품 분석
- **컬러별 자동 분류**: HSV 색상 공간을 활용한 지능형 색상 분류
- **사용자 친화적 GUI**: Tkinter 기반의 직관적인 인터페이스
- **배치 처리**: 다중 제품 이미지의 일괄 처리 및 분류
- **자동 저장**: 색상별 폴더 구조로 정리된 결과 저장

## 🛠️ 기술 스택

- **Python 3.8+**
- **Google Cloud Vision API**
- **OpenCV** - 이미지 처리 및 색상 분석
- **PIL/Pillow** - 이미지 조작
- **Tkinter** - GUI 인터페이스
- **NumPy** - 수치 계산

## 📋 설치 요구사항

1. **Python 3.8 이상**
2. **Google Cloud 계정 및 Vision API 활성화**
3. **서비스 계정 키 파일**

## 🔧 설치 방법

### 1. 저장소 클론
```bash
git clone https://github.com/kbcow/color-product-classifier.git
cd color-product-classifier
```

### 2. 의존성 패키지 설치
```bash
pip install -r requirements.txt
```

### 3. Google Cloud Vision API 설정
1. [Google Cloud Console](https://console.cloud.google.com/)에서 프로젝트 생성
2. Vision API 활성화
3. 서비스 계정 생성 및 키 파일 다운로드
4. 키 파일을 프로젝트 루트에 `service-account-key.json`으로 저장

### 4. 환경 변수 설정 (선택사항)
```bash
# .env 파일 생성
GOOGLE_APPLICATION_CREDENTIALS=./service-account-key.json
```

## 🚀 사용 방법

### 1. 애플리케이션 실행
```bash
python3 test.py
```

### 2. 이미지 선택
- "파일 선택" 버튼을 클릭하여 분석할 이미지 선택
- 지원 형식: JPG, JPEG, PNG, BMP, TIFF

### 3. 설정 조정
- **저장 폴더**: 결과 이미지가 저장될 디렉토리
- **최소 객체 크기**: 감지할 최소 제품 크기 (픽셀)

### 4. 분석 시작
- "이미지 분류 시작" 버튼 클릭
- Google Vision API를 통한 객체 감지 및 색상 분석
- 결과는 색상별 폴더에 자동 저장

## 📁 출력 구조

```
extracted_products/
├── blue/          # 파란색 제품들
├── red/           # 빨간색 제품들
├── green/         # 초록색 제품들
├── yellow/        # 노란색 제품들
├── orange/        # 주황색 제품들
├── purple/        # 보라색 제품들
├── cyan/          # 청록색 제품들
└── other/         # 기타 색상 제품들
```

## 🎨 색상 분류 기준

HSV 색상 공간을 기반으로 한 정확한 색상 분류:

- **파란색**: Hue 100-130
- **보라색**: Hue 130-160
- **빨간색**: Hue 160-180, 0-10
- **주황색**: Hue 10-25
- **노란색**: Hue 25-35
- **초록색**: Hue 35-85
- **청록색**: Hue 85-100

## 🔒 보안 주의사항

⚠️ **중요**: 서비스 계정 키 파일은 절대 Git에 커밋하지 마세요!

- `.gitignore`에 `*.json` 패턴이 포함되어 있습니다
- 키 파일은 로컬에서만 사용하고 안전하게 보관하세요
- 프로덕션 환경에서는 환경 변수나 보안 관리 서비스를 사용하세요

## 📝 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📞 문의

프로젝트에 대한 질문이나 제안사항이 있으시면 [Issues](https://github.com/kbcow/color-product-classifier/issues)를 통해 문의해 주세요.

## 🙏 감사의 말

- Google Cloud Vision API 팀
- OpenCV 커뮤니티
- Python 오픈소스 생태계
