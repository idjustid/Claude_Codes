# AI 투자 시스템 (AI Investor System)

9개의 병렬 AI 에이전트를 활용한 KRX 증권 자동 투자 분석 및 포트폴리오 생성 시스템

## 🎯 주요 기능

### 9개의 AI 에이전트

1. **섹터 리서처** - KRX에서 유망 기업 발굴
2. **티커 스크리너** - KRX 거래 가능 여부 검증
3. **재무 분석가** - KRX에서 재무제표 수집
4. **밸류에이션 분석가** - 다중 요인 평가 스코어링
5. **기관 투자 분석가** - 기관 투자자 흐름 추적
6. **리스크 분석가** - 상관관계 메트릭 구축
7. **포지션 할당자** - Kelly 법칙으로 포지션 크기 결정
8. **매매 계획자** - KRX 매수/매도 주문 생성
9. **리밸런싱 에이전트** - 포트폴리오 검토 및 리밸런싱 제안

### 특징

- ⚡ **병렬 처리**: 9개 에이전트가 동시에 작동
- 🇰🇷 **한국 시장 특화**: KRX (KOSPI/KOSDAQ) 전용
- 📊 **실시간 분석**: 최신 시장 데이터 기반 의사결정
- 🎨 **직관적인 UI**: 현대적이고 반응형 인터페이스
- 📈 **투명한 분석**: 각 에이전트의 작업 과정 및 결과 확인 가능

## 🚀 시작하기

### 필수 요구사항

- Node.js 18.0 이상
- npm 또는 yarn

### 설치

```bash
# 저장소 클론
git clone https://github.com/idjustid/Claude_Codes.git
cd Claude_Codes

# 의존성 설치
npm install
```

### 개발 서버 실행

```bash
npm run dev
```

브라우저에서 `http://localhost:5173` 접속

### 빌드

```bash
npm run build
```

빌드된 파일은 `dist/` 디렉토리에 생성됩니다.

## 💡 사용 방법

1. 초기 투자 금액 입력 (기본값: ₩10,000,000)
2. "포트폴리오 생성" 버튼 클릭
3. 9개 에이전트가 병렬로 분석 수행
4. 추천 포트폴리오 및 상세 분석 결과 확인

## 🛠️ 기술 스택

- **Frontend**: React 18, TypeScript
- **Build Tool**: Vite
- **UI Components**: Lucide React
- **AI Engine**: Claude (Anthropic API)
- **Styling**: Tailwind CSS (inline)

## 📊 데이터 소스

- yfinance
- Google Finance
- Naver Finance
- Daum Finance
- DART (전자공시시스템)

## ⚠️ 면책 사항

본 시스템은 교육 및 연구 목적으로 개발되었습니다. 실제 투자 결정을 내리기 전에 반드시 전문 금융 자문가와 상담하시기 바랍니다. 과거 성과가 미래 수익을 보장하지 않습니다.

## 📝 라이선스

MIT License

## 👤 작성자

NanoGenie

## 🤝 기여

이슈 및 풀 리퀘스트는 언제나 환영합니다!

---

**Built with ❤️ using Claude AI**
