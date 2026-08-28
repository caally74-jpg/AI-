# LLM-as-a-Judge 기반 다단계 캘리브레이션 에세이 자동채점 파이프라인의 설계 및 검증

**Design and Validation of a Multi-Stage Calibration Automated Essay Scoring Pipeline Based on LLM-as-a-Judge**

---

## 목차

- [초록](#초록)
- [Abstract](#abstract)
- [제1장 서론](#제1장-서론)
- [제2장 이론적 배경](#제2장-이론적-배경)
- [제3장 연구방법](#제3장-연구방법)
- [제4장 연구결과](#제4장-연구결과)
- [제5장 결론 및 논의](#제5장-결론-및-논의)
- [참고문헌](#참고문헌)

---

# 초록

## 국문 초록

**LLM-as-a-Judge 기반 다단계 캘리브레이션 에세이 자동채점 파이프라인의 설계 및 검증**

2028 대학입학제도 개편과 수행평가 강화로 서술형 평가의 비중이 증대되고 있으나, 현행 에세이 채점 체계는 대규모 채점의 시간·비용 부담, 평가자 간 일관성 부족, 진단적 피드백의 부재라는 구조적 한계를 지닌다. 이에 본 연구는 대규모 언어 모델(LLM)을 활용한 다단계 캘리브레이션 에세이 자동채점 파이프라인을 설계·구현·검증하여, 인간 평가자 수준의 자동채점이 가능한지를 실증적으로 규명하고자 하였다.

본 연구는 세 가지 연구 질문을 설정하였다. RQ1은 다단계 캘리브레이션 파이프라인의 에세이 평가에서의 인간 수준 채점 달성 가능성(QWK ≥ 0.63, RMSE ≤ 0.80)을, RQ2는 Score Calibrator의 최적 모델 구조 및 입력 특징 조합을, RQ3은 합성 에세이 기반 학습에서의 순환 편향(circular bias)의 실질적 영향을 검증하고자 하였다.

제안 시스템은 LLM Raw Rating(GPT-4o) → Score Calibrator(XGBoost 2-구성 가중 앙상블) → 분포 보정(순위 기반 분포 매핑) → 임계값 최적화(QWK 직접 최대화)의 다단계 순차 파이프라인으로 구성된다. Score Calibrator는 48개 입력 특징(텍스트 통계 20 + 로그 변환 3 + GPT-4o 점수 7 + 세부항목 11 + 학년 6 + 추가 1)을 사용하며, 정규화 강도가 상이한 두 구성(Config A: depth=5, 정상 정규화 × 0.6; Config B: depth=4, 강한 정규화 × 0.4)의 가중 앙상블로 편향-분산 트레이드오프를 최적화한다. 데이터는 AI-Hub 에세이 평가 데이터셋 5,240편(초등 6학년~고등 3학년, 0~3점 척도, 3명 평가자 평균)을 Train 3,668 / Val 786 / Test 786으로 분할하여 사용하였으며, 9단계 실험(E0~E8)을 수행하였다.

주요 연구 결과는 다음과 같다. 첫째(RQ1), 전체 파이프라인은 총점 QWK = 0.625, RMSE = 0.268을 달성하였다. RMSE 목표(≤ 0.80)는 크게 상회하였으나, QWK 목표(≥ 0.63)에는 0.005 차이로 근접 미달하였다. 4개 독립 실험(E7l~E7o)에서 QWK ≈ 0.625 ± 0.003으로 수렴하여 현재 입력 신호 품질 하의 실질적 성능 상한에 도달하였다. 카테고리별로는 표현(QWK = 0.764)에서 최고 성능을, 내용(QWK = 0.444)에서 최저 성능을 보여 뚜렷한 비대칭이 관찰되었다. 둘째(RQ2), 최적 모델은 XGBoost 2-구성 가중 앙상블이며, 캘리브레이션 전후 QWK 향상 폭은 +0.525(0.10 → 0.625)로 비선형 캘리브레이션의 극적인 효과를 실증하였다. LLM 모델 업그레이드(GPT-4o-mini → GPT-4o)로 Raw Score 상관이 r = 0.195에서 0.341로 향상되었으며, 구 LLM 점수(OLD_F) 제거가 QWK +0.008 향상을 가져와 다중 LLM 점수 간 신호 일관성의 중요성을 확인하였다. E8 학습곡선 분석에서 모든 모델이 STABLE 판정을 받아 과적합이 통제됨을 확인하였으며, Config B의 Train-Val RMSE Gap이 Config A 대비 47% 작아 강한 정규화의 과적합 억제 효과를 실증하였다. 셋째(RQ3), GPT-4o로 생성·채점한 600편의 합성 에세이에서 레벨별 품질 변별은 체계적으로 이루어졌으나, 합성 데이터를 캘리브레이터 학습에 추가할 경우 성능이 하락하여(Δ_bias < 0) 순환 편향의 실질적 위해를 확인하였다.

본 연구의 이론적 기여는 다음 네 가지이다. (1) LLM-as-a-Judge 패러다임을 교육 에세이 평가에 체계적으로 적용하는 다단계 캘리브레이션 아키텍처를 제시하였다. (2) LLM Raw Score와 전문가 점수 간의 비선형 관계를 실증하고, 선형 모델(Ridge, QWK ≈ 0.40) 대비 비선형 모델(XGBoost, QWK ≈ 0.55)의 우위(+0.15)를 검증하였다. (3) 자동채점 파이프라인의 성능 상한이 LLM Raw Score의 신호 품질(r = 0.34)과 점수 분포의 분산에 의해 구조적으로 결정됨을 규명하였다. (4) 합성 에세이 기반 학습에서 순환 편향의 실제적 위해를 Δ_bias 지표로 정량적으로 확인하였다. 실천적으로는 교사의 채점 부담 경감, 루브릭 차원별 차등 활용 전략(표현 차원 자동화, 내용 차원 인간 보완), 학생의 작문 역량 진단 피드백 제공이라는 시사점을 도출하였다.

본 연구는 적절한 비선형 캘리브레이션과 후처리 최적화가 이루어질 때, LLM API와 경량 캘리브레이터만으로 "실질적 일치(substantial agreement)" 수준(QWK ≥ 0.61)의 에세이 자동채점이 가능하다는 "조건부 긍정"의 답변을 제시한다. 이는 AI가 교사를 대체하는 것이 아니라, 교사가 더 나은 교육적 판단을 내릴 수 있도록 돕는 도구로 기능할 수 있음을 시사한다. 구술(구어) 평가로의 크로스모달 확장은 본 연구의 방법론을 기반으로 한 후속 연구 과제이다.

**주제어:** 에세이 자동 채점(AES), LLM-as-a-Judge, 다단계 캘리브레이션, XGBoost 앙상블, 순환 편향, 가중 카파 계수(QWK)

---

## Abstract

**Design and Validation of a Multi-Stage Calibration Automated Essay Scoring Pipeline Based on LLM-as-a-Judge**

With the expansion of the 2028 university entrance reform and the strengthening of performance-based assessment in South Korea, the demand for essay evaluation has increased significantly. However, current essay scoring practices suffer from structural limitations including high time and cost burdens for large-scale scoring, inconsistency among raters, and a lack of diagnostic feedback. This study aimed to design, implement, and validate a multi-stage calibration automated essay scoring pipeline utilizing Large Language Models (LLMs), empirically investigating whether human-level automated scoring is achievable.

Three research questions were addressed: (RQ1) whether the multi-stage calibration pipeline can achieve human-level scoring agreement (QWK ≥ 0.63) and accuracy (RMSE ≤ 0.80) in essay assessment; (RQ2) what the optimal model architecture and input feature combination for the Score Calibrator are and how much performance improvement calibration yields; and (RQ3) whether synthetic essay-based training provides additional performance gains and what the impact of circular bias is on actual performance.

The proposed system comprises a multi-stage sequential pipeline: LLM Raw Rating (GPT-4o) → Score Calibrator (XGBoost 2-configuration weighted ensemble) → distribution calibration (rank-based distribution mapping) → threshold optimization (direct QWK maximization). The Score Calibrator uses 48 input features (20 text statistics + 3 log-transformed + 7 GPT-4o scores + 11 sub-item scores + 6 grade-level + 1 additional) and combines two configurations with different regularization strengths (Config A: depth=5, normal regularization × 0.6; Config B: depth=4, strong regularization × 0.4) to optimize the bias-variance tradeoff. Data comprised the AI-Hub essay evaluation dataset of 5,240 essays (grades 6–12, 0–3 scale, averaged across 3 expert raters), split into Train 3,668 / Val 786 / Test 786. Nine experimental stages (E0–E8) were conducted.

Key findings are as follows. First (RQ1), the full pipeline achieved a total score QWK of 0.625 and RMSE of 0.268. The RMSE target (≤ 0.80) was substantially exceeded, while the QWK target (≥ 0.63) was narrowly missed by 0.005. Four independent experiments (E7l–E7o) converged at QWK ≈ 0.625 ± 0.003, confirming that the practical performance ceiling under the current input signal quality had been reached. By rubric category, Expression achieved the highest performance (QWK = 0.764) and Content the lowest (QWK = 0.444), revealing a pronounced asymmetry. Second (RQ2), the optimal model was a 2-configuration XGBoost weighted ensemble, with a pre-to-post calibration QWK improvement of +0.525 (0.10 → 0.625), demonstrating the dramatic effect of nonlinear calibration. The LLM model upgrade (GPT-4o-mini → GPT-4o) improved Raw Score correlation from r = 0.195 to 0.341, and removal of legacy LLM scores (OLD_F) yielded a +0.008 QWK improvement, confirming the importance of signal consistency across multiple LLM scores. Learning curve analysis (E8) confirmed all models received STABLE verdicts with no practical overfitting, and Config B exhibited a 47% smaller Train-Val RMSE gap compared to Config A, demonstrating the overfitting suppression effect of strong regularization. Third (RQ3), while 600 synthetic essays generated and scored by GPT-4o showed systematic quality differentiation across levels, adding synthetic data to calibrator training degraded performance (Δ_bias < 0), confirming the practical harm of circular bias.

The theoretical contributions are fourfold: (1) presenting a multi-stage calibration architecture that systematically applies the LLM-as-a-Judge paradigm to educational essay assessment; (2) empirically demonstrating the nonlinear relationship between LLM Raw Scores and expert scores, verifying the superiority of nonlinear models (XGBoost, QWK ≈ 0.55) over linear models (Ridge, QWK ≈ 0.40) by a margin of +0.15; (3) establishing that the performance ceiling of automated scoring pipelines is structurally determined by LLM Raw Score signal quality (r = 0.34) and score distribution variance; and (4) quantitatively confirming the practical harm of circular bias in synthetic essay-based training using the Δ_bias metric. Practical implications include reducing teachers' scoring burden, proposing a differentiated deployment strategy by rubric dimension (automating Expression, supplementing Content with human review), and providing diagnostic feedback on students' writing competencies.

This study provides a "conditionally affirmative" answer: automated essay scoring at the "substantial agreement" level (QWK ≥ 0.61) is achievable with appropriate nonlinear calibration and post-processing optimization using only LLM API calls and a lightweight calibrator. This suggests that AI can function not as a replacement for teachers, but as a tool that enables teachers to make better-informed educational decisions. Cross-modal extension to oral (spoken) assessment remains a future research direction building on the methodology established in this study.

**Keywords:** Automated Essay Scoring (AES), LLM-as-a-Judge, Multi-Stage Calibration, XGBoost Ensemble, Circular Bias, Quadratic Weighted Kappa (QWK)

---

# 제1장 서론

## 1.1 연구의 배경

### 1.1.1 서술형 평가 확대와 자동 채점의 필요성

21세기 교육의 핵심 역량으로 비판적 사고와 표현 능력이 강조됨에 따라, 학생이 자신의 지식을 체계적으로 서술하고 논증하는 능력 — 이른바 **작문 역량(writing competency)** — 의 중요성이 전 세계적으로 부각되고 있다(OECD, 2019; P21, 2015). 이러한 국제적 흐름 속에서, 한국 교육 현장에서도 서술형 평가에 대한 제도적·기술적 변화가 가속화되고 있다.

첫째, **2028 대학입학제도 개편**은 수능에서의 서술형 문항 도입과 수행평가의 다양화를 통해, 학생의 사고력과 표현력을 종합적으로 평가하는 방향으로 설계되고 있다(교육부, 2023). 이에 따라 학교 현장에서는 에세이, 보고서, 논술 등 서술형 평가의 빈도와 비중이 증가할 것으로 예상된다.

둘째, **2022 개정 교육과정**은 "자기 생각을 논리적으로 표현하는 능력"을 범교과 핵심역량으로 명시하고, 과정 중심 평가와 수행평가의 강화를 통해 학생의 사고와 표현 과정 자체를 평가 대상으로 삼고 있다(교육부, 2022). 이는 전통적인 객관식 중심의 평가 체계에서 서술형 평가 중심으로의 전환을 의미한다.

셋째, **국제 바칼로레아(International Baccalaureate; IB) 프로그램의 국내 도입**이 확대되고 있다. IB 교육과정은 모든 과목에서 에세이와 확장 논문(Extended Essay)을 핵심 평가 요소로 포함하며, 이에 대한 체계적인 채점이 필수적이다(IBO, 2020). 대구, 제주 등에서 시작된 IB 인증 학교의 확산은 서술형 평가의 수요를 전국적으로 확대시키고 있다.

### 1.1.2 대규모 에세이 채점의 구조적 한계

서술형 평가 확대의 필요성에도 불구하고, 현행 에세이 채점 체계는 다음의 네 가지 구조적 한계를 지닌다.

**첫째, 대규모 채점의 시간·비용 부담이다.** 교사 1인이 학생 30~40명의 에세이를 루브릭에 따라 분석적으로 채점하려면, 에세이 1편당 평균 5~10분의 순수 채점 시간이 소요된다. 학급당 1회 에세이 과제에 2.5~7시간이 필요하며, 여기에 피드백 작성, 이의 처리 등의 행정 부담이 추가된다. 이러한 시간·인건비의 집약적 구조는 서술형 평가의 빈번한 실시를 원천적으로 제약한다.

**둘째, 평가의 일관성 부족이다.** 에세이 채점은 교사의 주관적 판단에 의존하며, 채점 당일의 피로도, 이전 에세이와의 비교 효과(contrast effect) 등이 채점에 영향을 미친다(Eckes, 2011). 다수 에세이를 순차적으로 채점하는 과정에서 채점 기준의 점진적 이동(rater drift)이 발생하며, 이는 선행 연구에서 반복적으로 보고된 에세이 채점의 고질적 문제이다(Weigle, 2002; Shermis & Burstein, 2013).

**셋째, 진단적 피드백의 부재이다.** 현행 에세이 채점에서 평가 결과는 흔히 단일 점수나 간략한 코멘트로 요약될 뿐, 학생이 표현·구성·내용의 어떤 측면에서 강점이 있고 어떤 측면에서 개선이 필요한지에 대한 구조화된 진단 정보를 체계적으로 제공하지 못한다. 이는 에세이 평가가 총괄적 평가(summative assessment)에 머무르고, 형성적 평가(formative assessment)로서의 잠재력을 충분히 발휘하지 못하게 하는 요인이다.

**넷째, 채점자 간 불일치와 공정성 문제이다.** 에세이의 분석적 채점에서 평가자 간 일치도(IRR)는 차원에 따라 .50~.80으로 변동이 크다(Weigle, 2002). 특히 내용(content) 평가에서는 교사 간 해석의 차이가 발생하기 쉬우며, 이는 학생 입장에서 "어떤 교사에게 배정되느냐에 따라 점수가 달라지는" 공정성 문제를 초래한다.

### 1.1.3 AI 기술의 발전과 자동 채점의 가능성

대규모 언어 모델(Large Language Model; LLM)의 급속한 발전은 상기 구조적 한계를 기술적으로 극복할 수 있는 가능성을 열고 있다. 특히 LLM-as-a-Judge 패러다임(Zheng et al., 2023)의 등장은 LLM을 텍스트 품질의 자동 평가자로 활용하는 새로운 접근을 제시하였으며, 이를 교육 평가에 적용하려는 시도가 활발히 이루어지고 있다(Mizumoto & Eguchi, 2023; Yancey et al., 2023).

그러나 LLM을 에세이 자동 채점에 적용하기 위해서는 다음의 세 가지 기술적 도전이 해결되어야 한다. **첫째**, LLM의 원점수(Raw Score)는 인간 전문가의 점수 분포와 체계적으로 상이한 패턴을 보이므로, 이를 전문가 수준으로 정렬(alignment)하는 **캘리브레이션** 기술이 필수적이다. 특히 LLM 원점수와 전문가 점수 간의 관계가 비선형적일 수 있으므로, 이를 포착할 수 있는 비선형 캘리브레이션 방법론이 필요하다. **둘째**, 채점 성능의 상한을 결정하는 **LLM Raw Score의 신호 품질**을 극대화하기 위한 체계적인 LLM 최적화(프롬프트 설계, 모델 선택, 세부항목 설계)가 선행되어야 한다. **셋째**, 학습 데이터 부족을 해결하기 위해 합성 에세이를 활용하되, LLM이 자신이 생성한 에세이를 자신이 채점하는 **순환 편향(circular bias)**의 실질적 영향을 진단해야 한다.

---

## 1.2 문제의 제기

선행 연구의 검토 결과, LLM 기반 에세이 자동 채점 분야에서는 다음의 세 가지 측면에서 연구 공백(research gap)이 존재한다.

**첫째, LLM 원점수의 비선형 캘리브레이션에 대한 연구가 부족하다.** 기존 연구(Mizumoto & Eguchi, 2023; Yancey et al., 2023)는 LLM의 원점수를 직접 사용하거나, 단순 선형 보정만을 적용하여 성능을 보고하였다. 그러나 LLM 원점수와 전문가 점수 간의 관계는 비선형적일 수 있으며, 이를 포착하기 위한 **다단계 비선형 캘리브레이션** 방법론은 체계적으로 탐색되지 않았다. 특히 캘리브레이션 후 후처리(분포 보정, 임계값 최적화)를 통한 추가 성능 향상의 가능성은 거의 다루어지지 않았다.

**둘째, 한국어 에세이에 대한 LLM 자동 채점 연구가 부재하다.** 에세이 자동 채점의 주요 벤치마크(ASAP, SHL Labs 등)는 영어 에세이에 한정되어 있으며, 한국어 에세이에 대한 LLM 기반 자동 채점의 체계적 검증은 이루어지지 않았다. 한국어는 영어와 문법 구조, 어휘 체계, 문장 구성 방식이 상이하여, 영어 기반 연구 결과를 직접 적용할 수 없다.

**셋째, LLM-as-a-Judge의 합성 데이터 순환 편향에 대한 정량적 진단이 부재하다.** LLM으로 합성 데이터를 생성하고 동일 LLM으로 채점하는 접근에서 발생하는 자기 선호 편향(self-preference bias)의 존재는 확인되었으나(Panickssery et al., 2024; Stureborg et al., 2024), 이를 교육 평가 맥락에서 **정량적으로 측정**하고, 합성 데이터가 캘리브레이터 학습에 미치는 **실질적 영향**을 진단하는 방법론은 확립되지 않았다.

이상의 연구 공백은 단순한 기술적 미비가 아니라, 서술형 평가 확대라는 교육 현장의 실질적 필요(2028 대입, 수행평가 강화)와 기술적 가능성(LLM의 발전) 사이의 **간극(gap)**을 의미한다. 본 연구는 이 간극을 메우기 위해, LLM 기반 다단계 캘리브레이션 에세이 자동채점 파이프라인을 설계·구현·검증한다.

---

## 1.3 연구의 목적

본 연구의 목적은 LLM-as-a-Judge 패러다임에 기반한 **다단계 캘리브레이션 에세이 자동채점 파이프라인**을 설계·구현하고, AI-Hub 에세이 평가 데이터에서 인간 평가자 수준의 채점 성능을 달성할 수 있는지를 실증적으로 검증하는 것이다.

이를 위해 본 연구는 다음의 세 가지 구체적 연구 질문에 답하고자 한다.

**RQ1.** LLM 기반 다단계 캘리브레이션 파이프라인은 에세이 평가에서 인간 평가자 수준의 채점 일치도(QWK ≥ 0.63)와 정확도(RMSE ≤ 0.80)를 달성할 수 있는가?

**RQ2.** 범용 Score Calibrator의 최적 모델 구조 및 입력 특징 조합은 무엇이며, 캘리브레이션 전후의 성능 향상 폭은 어느 정도인가?

**RQ3.** 합성 에세이 기반 학습은 Score Calibrator 대비 추가적인 성능 향상을 제공하는가? 그리고 합성 데이터 활용 시 순환 편향(circular bias)은 어느 정도이며, 실제 성능에 어떤 영향을 미치는가?

---

## 1.4 연구의 범위와 한정

본 연구의 범위와 한정을 명시한다.

**첫째, 평가 대상.** 본 연구는 AI-Hub 에세이 평가 데이터셋을 대상으로 한다. 초등학교 6학년부터 고등학교 3학년까지 6개 학년의 에세이 총 5,240편으로 구성되며, 3명의 전문 평가자가 0~3점 척도(0.5단위)로 채점한 분석적 채점 데이터이다.

**둘째, 에세이 유형.** 본 연구의 데이터는 프롬프트 기반의 **유도 작문(글짓기)** 유형에 한정된다. 설명문, 논설문, 보고서 등 다른 에세이 유형으로의 일반화는 후속 연구로 남긴다.

**셋째, 평가 양식.** 본 연구의 범위는 **에세이(문어) 평가 도메인으로 한정한다.** 구술(구어) 평가로의 확장은 본 연구에서 확립된 캘리브레이션 방법론과 성능 베이스라인을 기반으로 후속 연구에서 수행한다.

**넷째, 언어.** 한국어 에세이만을 대상으로 한다.

**다섯째, 시스템의 위상.** 본 시스템은 교사를 대체하는 것이 아니라, 교사의 채점을 보조하는 **도구적 위상**을 갖는다. 특히 고부담 평가(입시, 선발)에서는 교사의 최종 판단이 우선한다.

---

## 1.5 연구의 의의

### 1.5.1 학술적 의의

본 연구의 학술적 의의는 다음 네 가지로 요약된다.

**첫째**, LLM-as-a-Judge 패러다임을 **교육 에세이 평가**라는 구체적이고 실용적인 도메인에 체계적으로 적용하는 **다단계 캘리브레이션 파이프라인**을 제시한다. 기존 연구가 LLM의 원점수를 직접 사용하거나 단순 보정에 머문 것과 달리, 본 연구는 LLM Raw Rating → 비선형 캘리브레이션(XGBoost) → 분포 보정 → 임계값 최적화의 순차 파이프라인을 설계하고 검증한다.

**둘째**, LLM 원점수와 전문가 점수 간의 **비선형 관계**를 실증하고, 비선형 캘리브레이션의 필수성을 이론적으로 뒷받침한다. 선형 모델(Ridge 회귀)과 비선형 모델(XGBoost)의 체계적 비교를 통해, LLM 출력 보정에서의 비선형 접근의 우위를 검증한다.

**셋째**, 자동채점 파이프라인의 **성능 상한의 구조적 결정 요인**을 분석한다. LLM Raw Score의 신호 품질과 점수 분포의 분산이 캘리브레이션 성능의 상한을 어떻게 결정하는지를 실증적으로 규명함으로써, 자동채점 시스템 설계에 대한 이론적 지침을 제공한다.

**넷째**, 합성 에세이 기반 학습에서의 **순환 편향(circular bias)을 교육 평가 맥락에서 정량적으로 진단**한다. 합성 데이터가 캘리브레이터 학습에 미치는 실질적 영향을 Δ_bias 지표로 측정하여, LLM-as-a-Judge 연구에서 합성 데이터 활용의 위험을 실증적으로 확인한다.

### 1.5.2 실천적 의의

**첫째**, 2028 대입 개편과 수행평가 강화에 대비하여, LLM API와 경량 캘리브레이터만으로 대규모 에세이 자동 채점이 기술적으로 가능함을 입증함으로써, **교육 정책 수립의 근거**를 제공한다.

**둘째**, 교사의 채점 부담을 경감하고, 학생에게 루브릭 차원별(표현·구성·내용) 구체적 진단 피드백을 제공함으로써, 에세이 평가의 **형성적 평가(formative assessment)** 도구로서의 가치를 높인다.

**셋째**, 루브릭 차원별 차등 성능 분석을 통해, 자동채점이 효과적인 차원(예: 표현)과 인간 전문가의 보완이 필요한 차원(예: 내용)을 식별하여, 교육 현장의 **현실적 도입 전략**을 제시한다.

---

## 1.6 용어의 정의

본 연구에서 사용하는 주요 용어를 다음과 같이 정의한다.

| 용어 | 정의 |
|---|---|
| **에세이 자동 채점 (Automated Essay Scoring; AES)** | 학생이 작성한 에세이를 컴퓨터 시스템이 자동으로 채점하는 기술. 본 연구에서는 LLM을 1차 채점자로 활용하고, 캘리브레이션을 통해 전문가 수준으로 보정하는 접근을 취한다. |
| **LLM-as-a-Judge** | 대규모 언어 모델을 텍스트 품질의 자동 평가자로 활용하는 패러다임(Zheng et al., 2023). 본 연구에서는 GPT-4o를 에세이 텍스트의 구조화된 루브릭 기반 채점에 적용한다. |
| **Score Calibrator** | LLM의 원점수(Raw Score)와 텍스트 통계 등 다차원 입력을 받아, 인간 전문가 점수를 예측하는 비선형 보정 모델. 본 연구에서는 XGBoost 2-구성 가중 앙상블을 사용한다. |
| **다단계 캘리브레이션** | LLM Raw Score를 전문가 수준으로 보정하는 순차적 과정. Score Calibrator(비선형 보정) → 분포 보정(순위 기반 분포 매핑) → 임계값 최적화(QWK 직접 최대화)의 단계로 구성된다. |
| **순환 편향 (Circular Bias)** | LLM이 합성 에세이의 생성자인 동시에 채점자인 경우, 자신의 생성 패턴에 친숙한 텍스트를 체계적으로 높게 채점하는 편향. 자기 선호 편향(self-preference bias)의 하위 유형이다. 본 연구에서는 $\Delta_{\text{bias}} = \text{QWK}_{\text{with\_synthetic}} - \text{QWK}_{\text{without\_synthetic}}$으로 그 영향을 측정한다. |
| **QWK (Quadratic Weighted Kappa)** | 시스템 점수와 전문가 점수 간의 순서적 일치도를 측정하는 지표. 우연에 의한 일치를 보정하며, 0(무작위)~1(완전 일치) 범위의 값을 갖는다. Landis & Koch(1977) 기준 0.61 이상이 "실질적 일치(substantial agreement)"에 해당한다. |
| **RMSE (Root Mean Square Error)** | 시스템 점수와 전문가 점수 간의 절대적 오차를 측정하는 지표. 값이 작을수록 예측 정확도가 높다. |

---

## 1.7 논문의 구성

본 논문은 총 5개 장으로 구성된다.

**제1장 서론**에서는 연구의 배경, 문제의 제기, 연구의 목적과 질문, 범위와 한정, 의의, 용어의 정의를 기술하였다.

**제2장 이론적 배경**에서는 본 연구의 이론적 토대가 되는 선행연구를 검토한다. 에세이 평가의 이론적 기반, 자동 채점의 발전과 현황, LLM-as-a-Judge 패러다임, 점수 캘리브레이션과 후처리 최적화, 합성 데이터와 LLM 편향, 앙상블 학습과 정규화의 여섯 분야를 포괄하며, 선행연구의 한계와 본 연구의 위치를 규명한다.

**제3장 연구방법**에서는 시스템 아키텍처(LLM Raw Rater → Score Calibrator → 후처리 최적화), 9단계 실험 계획(E0~E8), 데이터 구축 전략(AI-Hub 에세이 5,240편), 합성 에세이 순환 편향 진단 설계, 평가 지표 및 검증 체계를 상세히 기술한다.

**제4장 연구결과**에서는 9단계 실험(E0~E7 및 E8 학습곡선 분석)의 결과를 보고한다. 데이터 구축(E0), LLM Raw Rater 최적화(E1), Score Calibrator 학습 및 평가(E2~E3), 합성 에세이 순환 편향 진단(E4), 후처리 최적화(E6~E7), 학습곡선 안정성 분석(E8)의 결과를 순차적으로 제시하고, 각 연구 질문에 대한 답변을 도출한다.

**제5장 결론 및 논의**에서는 연구 결과를 종합적으로 논의하고, 네 가지 이론적 기여와 실천적 시사점을 도출한다. 연구의 한계를 다섯 가지 측면에서 논의하고, 단기·중기·장기 후속 연구 방향을 제시하며, 최종 결론을 도출한다.

```
┌─────────────────────────────────────────────────────────┐
│                  논문의 전체 구조                         │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  제1장 서론                                              │
│  ├─ 배경: 서술형 평가 확대, 에세이 채점 한계, LLM 가능성│
│  ├─ 문제: 3대 연구 공백                                  │
│  └─ 목적: RQ1~RQ3                                        │
│       ↓                                                  │
│  제2장 이론적 배경                                       │
│  ├─ 에세이 평가 이론                                     │
│  ├─ 자동 채점 발전사·벤치마크                            │
│  ├─ LLM-as-a-Judge                                       │
│  ├─ 캘리브레이션·후처리 최적화                           │
│  ├─ 합성 데이터·순환 편향                                │
│  ├─ 앙상블 학습·정규화                                   │
│  └─ 연구 공백 → 본 연구의 위치                           │
│       ↓                                                  │
│  제3장 연구방법                                          │
│  ├─ 시스템 아키텍처                                      │
│  ├─ 9단계 실험 계획 (E0~E8)                              │
│  ├─ 데이터 구축·합성 에세이 순환 편향 진단               │
│  └─ 평가 체계 (QWK, RMSE)                                │
│       ↓                                                  │
│  제4장 연구결과                                          │
│  ├─ E0~E7 실험 결과 + E8 학습곡선 분석                   │
│  └─ RQ1~RQ3 답변                                         │
│       ↓                                                  │
│  제5장 결론 및 논의                                      │
│  ├─ 이론적 기여 (4가지)                                  │
│  ├─ 실천적 시사점                                        │
│  ├─ 한계 (5가지)                                         │
│  └─ 후속 연구 방향 (단기·중기·장기)                      │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

---

# 제2장 이론적 배경

본 장에서는 본 연구의 이론적 토대를 구성하는 여섯 개 분야의 선행연구를 검토한다. 에세이 평가의 이론적 기반(2.1), 자동 채점의 발전과 현황(2.2), LLM-as-a-Judge 패러다임(2.3), 점수 캘리브레이션과 후처리 최적화(2.4), 합성 데이터와 LLM 편향(2.5), 앙상블 학습과 정규화(2.6)를 순차적으로 검토한 후, 선행연구의 종합과 본 연구의 위치를 규명한다(2.7).

---

## 2.1 에세이 평가의 이론적 기반

### 2.1.1 에세이 평가의 개념과 유형

에세이 평가(Essay Assessment)는 학생이 특정 과제에 대해 서술형으로 응답하고, 그 응답의 질을 평가자가 판정하는 평가 방식이다. Weigle(2002)은 작문 평가를 학습자의 작문 능력을 체계적으로 측정하는 방법으로 정의하면서, 그 유형을 크게 **직접 평가(direct assessment)**와 **간접 평가(indirect assessment)**로 구분하였다. 직접 평가는 학생이 실제로 작성한 에세이를 평가하는 것이고, 간접 평가는 작문의 특정 측면(예: 문법 지식, 어휘력)을 객관식 등으로 측정하는 것이다.

교육 평가 맥락에서 에세이의 유형은 과제의 구조화 수준에 따라 다음과 같이 분류된다(Weigle, 2002; Hamp-Lyons, 2003):

| 유형 | 형태 | 평가 초점 | 예시 |
|---|---|---|---|
| **통제 작문(Controlled Writing)** | 주어진 틀에 맞춰 작성 | 문법·어휘 정확성 | 문장 완성, 문단 재구성 |
| **유도 작문(Guided Writing)** | 프롬프트에 기반하여 작성 | 내용·구성·표현 | 글짓기, 주제 에세이 |
| **자유 작문(Free Writing)** | 자유 주제로 작성 | 창의성·독창성 | 수필, 독서 감상문 |
| **논술(Argumentative Essay)** | 논제에 대한 찬반 논증 | 논리적 구성·근거 제시 | 토론 에세이, 논설문 |

본 연구의 대상은 **유도 작문(Guided Writing)** 유형으로, AI-Hub 에세이 평가 데이터는 학년별 프롬프트에 기반하여 학생이 작성한 글짓기 에세이이다. 이 유형은 평가 조건의 표준화가 용이하고, 채점 기준의 구조화가 가능하며, 자동 채점의 적용에 적합한 형태이다.

### 2.1.2 에세이 평가의 구인(Construct)

에세이 평가가 측정하고자 하는 구인(construct)은 연구 전통에 따라 다양하게 정의되어 왔다.

**작문 능력(Writing Ability) 전통.** Grabe & Kaplan(1996)은 작문 능력을 언어적 지식(linguistic knowledge), 담화 지식(discourse knowledge), 사회언어학적 지식(sociolinguistic knowledge)의 복합체로 정의하였다. 이 모형은 작문 평가의 다차원성을 강조하며, 단일 점수로의 환원이 어려운 구인의 복잡성을 반영한다.

**교과 작문 능력 전통.** 본 연구가 직접적으로 관련되는 것은, 교과 맥락에서의 작문 능력이다. AI-Hub 에세이 평가 데이터의 채점 루브릭은 다음의 세 가지 하위 차원으로 구성된다:

1. **표현(Expression)**: 문법의 정확성, 어휘 선택의 적절성, 문장 표현의 명료성. 언어적 형식의 질을 반영한다.
2. **구성(Structure)**: 문단 연결의 자연스러움, 문단 구조의 적절성, 논리적 일관성, 분량의 적정성, 전체 구성의 체계성. 담화 구조의 질을 반영한다.
3. **내용(Content)**: 주제 명료성, 창의성, 프롬프트 이해도. 내용의 적절성과 깊이를 반영한다.

이 세 하위 차원과 이들의 종합인 총점(Total)은 본 연구의 Score Calibrator가 독립적으로 예측하는 4개 타겟 변수에 해당하며, 시스템의 구인 타당도(construct validity)의 이론적 근거를 제공한다.

### 2.1.3 에세이 평가의 채점 방법론

에세이 평가의 채점은 전통적으로 **총체적 채점(holistic scoring)**과 **분석적 채점(analytic scoring)**으로 구분된다(Weigle, 2002).

**총체적 채점**은 에세이의 전반적 인상에 기반하여 단일 점수를 부여하는 방식으로, 채점의 효율성이 높으나 진단적 정보를 제공하지 못한다. **분석적 채점**은 사전 정의된 루브릭의 각 차원에 대해 개별 점수를 부여하는 방식으로, 채점에 시간이 더 소요되나 학생의 강점·약점에 대한 상세한 진단이 가능하다.

본 연구의 AI-Hub 데이터는 **분석적 채점** 방식으로 채점되었다. 3명의 전문 평가자가 표현, 구성, 내용의 세 차원과 총점에 대해 각각 독립적으로 0~3점(0.5단위)을 부여하고, 이들의 평균이 최종 점수로 산출된다. 분석적 채점은 자동 채점 시스템의 설계에서 두 가지 이점을 제공한다. 첫째, 각 루브릭 차원의 성능을 독립적으로 분석하여 시스템의 강점·약점을 파악할 수 있다. 둘째, 학생에게 차원별 피드백을 제공함으로써 형성적 평가 도구로서의 가치를 높인다.

### 2.1.4 평가자 간 일치도와 채점의 질

에세이 평가의 품질을 결정하는 핵심 요인은 평가자 간 일치도(Inter-Rater Reliability; IRR)이다. Cohen(1960)이 제안한 카파 계수의 기본 공식은 다음과 같다:

$$\kappa = \frac{p_o - p_e}{1 - p_e}$$

여기서 $p_o$는 관찰된 일치 비율(observed agreement), $p_e$는 우연에 의한 기대 일치 비율(expected agreement)이다. Landis & Koch(1977)의 분류에 따르면, QWK(또는 Cohen's Kappa) 기준으로 0.61~0.80은 "실질적 일치(substantial agreement)", 0.81 이상은 "거의 완벽한 일치(almost perfect agreement)"에 해당한다.

에세이 평가에서 보고된 IRR 수치는 일반적으로 .60~.85 범위이다(Weigle, 2002; Shermis & Burstein, 2013). 총체적 채점에서는 평가자 간 상관이 .70~.85로 비교적 높으나, 분석적 채점에서는 차원에 따라 .50~.80으로 변동이 크다. 특히 내용(content)과 같은 상위 인지적 차원은 표현(expression)과 같은 형식적 차원보다 IRR이 낮은 경향이 있다(Weigle, 2002). 이러한 IRR의 차원별 차이는 자동 채점 시스템의 성능 해석에서도 중요한 기준선이 된다.

자동 채점 시스템의 성능은 인간 IRR을 상한선(upper bound)으로 상정하여 평가하는 것이 관례이다. 즉, 인간 평가자 간에도 합의하지 못하는 수준에서 AI가 "정답"을 맞추는 것은 원리적으로 불가능하며, 인간 IRR에 근접하는 것이 현실적 목표이다.

Eckes(2011)는 평가자 편향(rater bias)의 유형을 엄격도 편향(severity bias), 중앙화 경향(central tendency), 후광 효과(halo effect), 채점자 표류(rater drift)로 분류하였다. 이들 편향은 대규모 에세이 채점에서 불가피하게 발생하며, 자동 채점 시스템의 도입 근거 중 하나가 된다. 기계 채점은 피로나 감정에 의한 변동이 없으므로, **일관성(consistency)** 면에서 인간 평가자에 대한 구조적 우위를 가진다. 그러나 이 일관성이 정확성(accuracy)을 보장하는 것은 아니며, 이 구분은 결과 해석에서 중요하다.

---

## 2.2 자동 채점의 발전과 현황

### 2.2.1 에세이 자동 채점(AES)의 발전사

에세이 자동 채점(Automated Essay Scoring; AES)은 자동 채점 분야에서 가장 긴 역사와 풍부한 연구 축적을 가진 영역이다. 그 발전은 크게 네 세대로 구분된다.

**제1세대: 통계적 특징 기반 (1966~2000년대 초).** Page(1966)의 PEG(Project Essay Grade)에서 시작된 이 접근은 에세이의 표면적 특징(단어 수, 문장 길이, 어휘 다양도 등)과 전문가 점수 간의 통계적 상관을 학습하는 것이었다. ETS의 e-rater(Attali & Burstein, 2006)도 이 패러다임에 속하며, 현재까지도 상용 시스템에서 사용되고 있다.

**제2세대: 기계학습 기반 (2000~2010년대 중반).** 서포트 벡터 머신(SVM), 랜덤 포레스트 등의 기계학습 모델을 활용하여, 수작업으로 설계된 특징(hand-crafted features)을 입력으로 에세이 점수를 예측하는 접근이다(Chen & He, 2013). 이 세대에서 특징 공학(feature engineering)의 중요성이 부각되었다.

**제3세대: 딥러닝 기반 (2010년대 중반~2020년대 초).** LSTM, CNN, BERT 등 심층 학습 모델을 활용하여, 에세이 텍스트로부터 자동으로 특징을 추출하는 접근이다(Taghipour & Ng, 2016; Yang et al., 2020). 수작업 특징 설계의 부담이 감소하였으나, 해석 가능성(interpretability)의 저하가 문제로 지적되었다.

**제4세대: LLM 기반 (2023년~현재).** GPT-4, Claude 등 대규모 언어 모델을 채점자로 직접 활용하거나(LLM-as-a-Judge), LLM의 출력을 후보정하는 접근이다(Zheng et al., 2023; Mizumoto & Eguchi, 2023). 이 세대의 핵심 특징은 **제로샷/퓨샷 학습**이 가능하여 대규모 라벨링 데이터 없이도 채점이 가능하다는 점이나, LLM의 채점 편향과 캘리브레이션 문제가 새로운 연구 과제로 부상하였다.

본 연구는 제4세대(LLM 기반)에 속하되, LLM의 원점수를 그대로 사용하지 않고 다단계 캘리브레이션을 통해 후보정하는 하이브리드 접근을 취한다. 이는 제2세대의 특징 공학(LLM 점수 + 텍스트 통계를 입력 특징으로 활용)과 제4세대의 LLM 채점 능력을 결합한 것으로, 두 세대의 장점을 통합하는 시도이다.

### 2.2.2 국내외 자동 에세이 채점 벤치마크

자동 에세이 채점의 성능 수준을 판단하기 위한 주요 벤치마크는 다음과 같다.

**ASAP(Automated Student Assessment Prize).** Kaggle에서 2012년에 개최된 대표적 AES 대회로, 8개 에세이 세트에 대해 QWK를 기준으로 성능을 평가하였다. 상위 팀들은 QWK .70~.81을 달성하였으며, 이후 자동 채점 연구의 사실상 표준 벤치마크로 기능하고 있다.

**SHL Labs.** LLM을 활용한 Pseudo-labeling 기법으로 데이터 희소성 문제를 해결하고, 에세이 평가 모델을 개발하였다. 9,669건의 문어 데이터로 검증하여 QWK .659와 RMSE .623을 달성하였다.

**Tutorus Labs.** ASR 전사 텍스트와 텍스트 특징을 결합하여 4개 루브릭 항목 점수를 예측하는 LLM 기반 자동 채점 시스템을 개발하였다. 34,212개 발화(2,640명)를 사용하여 QWK 0.6227, RMSE 0.8381을 달성하였다.

이들 벤치마크 시스템과 본 연구의 비교는 [표 2-1]과 같다.

[표 2-1] 자동 채점 벤치마크 시스템과 본 연구의 비교

| 차원 | ASAP (상위팀) | SHL Labs | Tutorus Labs | **본 연구** |
|---|---|---|---|---|
| 평가 대상 | 영어 에세이 | 영어 문어 | 한국어 구술 (ASR 전사) | **한국어 에세이** |
| 평가 초점 | 종합적 품질 | 문법 역량 | 형식 + 일부 내용 | **표현·구성·내용 + 총점** |
| 채점 근거 | 수작업 특징 + ML | LLM + Pseudo-labeling | ASR + LLM | **LLM-as-a-Judge + 다단계 캘리브레이션** |
| 데이터 규모 | ~12,000편 | ~9,700건 | ~34,000건 | **5,240편** |
| 성능 (QWK) | .70~.81 | .659 | .6227 | **목표 ≥ .63** |

### 2.2.3 자동 채점의 핵심 성능 지표

자동 채점 시스템의 성능은 시스템 점수와 인간 전문가 점수 간의 일치도로 평가된다. 가장 널리 사용되는 두 지표는 다음과 같다.

**가중 카파 계수(Quadratic Weighted Kappa; QWK).** Cohen(1960)이 제안한 카파 통계량의 가중 확장으로, 순서형 변수에 대한 평가자 간 일치도를 측정한다. 가중치 행렬은 이차 가중(quadratic weighting)을 사용하여, 점수 차이가 클수록 더 큰 불일치 패널티를 부여한다. ASAP 대회에서 표준 지표로 채택된 이후 자동 채점 분야의 사실상 표준이 되었다.

QWK의 중요한 특성 중 하나는 **점수 분포에 대한 민감성**이다. 점수가 특정 구간에 편중될수록 기대 일치도(expected agreement)가 높아져, 동일한 정확도에서도 QWK가 낮게 산출되는 경향이 있다. 이는 점수 분포가 편중된 데이터셋에서 QWK를 해석할 때 반드시 고려해야 할 사항이다.

**평균 제곱근 오차(Root Mean Square Error; RMSE).** 예측 점수와 실제 점수 간의 절대적 거리를 측정한다. QWK가 순서적 일치도(상대적 순위의 일관성)를 측정한다면, RMSE는 절대적 정확도(점수의 근접성)를 측정하므로, 두 지표는 상호 보완적이다.

---

## 2.3 LLM-as-a-Judge 패러다임

### 2.3.1 패러다임의 등장과 핵심 원리

LLM-as-a-Judge는 대규모 언어 모델을 텍스트 품질의 자동 평가자로 활용하는 패러다임으로, Zheng et al.(2023)이 LMSYS Chatbot Arena의 자동 평가 방법으로 제안하면서 본격적으로 주목받기 시작하였다. 이 패러다임의 핵심 원리는 다음과 같다:

1. **프롬프트 기반 평가**: LLM에게 평가 기준(루브릭)과 평가 대상 텍스트를 프롬프트로 제공하고, 점수와 근거를 생성하도록 한다.
2. **제로샷/퓨샷 적용**: 별도의 학습 데이터 없이도 프롬프트만으로 채점이 가능하다.
3. **구조화 출력**: JSON 등 구조화된 형식으로 채점 결과를 출력하여, 후속 처리(캘리브레이션 등)를 용이하게 한다.

### 2.3.2 LLM-as-a-Judge의 알려진 편향

LLM을 평가자로 사용할 때 발생하는 체계적 편향은 다음과 같이 분류된다(Zheng et al., 2023; Li et al., 2024):

**위치 편향(Position Bias).** 두 응답을 비교 평가할 때, 첫 번째 또는 두 번째에 제시된 응답을 체계적으로 선호하는 경향이다. 본 연구에서는 비교 평가가 아닌 절대 평가를 수행하므로, 이 편향의 영향은 제한적이다.

**장문 편향(Verbosity Bias).** 더 길고 상세한 응답을 높이 평가하는 경향이다. 에세이 평가에서는 장문 편향이 분량과 내용 충실도를 혼동하게 할 수 있어, 세부항목별 구조화된 채점이 이를 완화하는 데 중요하다.

**자기 선호 편향(Self-Preference Bias).** LLM이 자신의 생성 스타일에 부합하는 텍스트를 높이 평가하는 경향이다(Panickssery et al., 2024). 이 편향은 합성 에세이를 동일 LLM이 채점할 때 순환 편향(circular bias) 문제로 이어지며, 2.5절에서 상세히 논의한다.

**점수 분포 편향(Score Distribution Bias).** LLM이 특정 점수 범위(주로 중간~상위)에 점수를 집중시키고, 극단적 점수를 잘 부여하지 않는 경향이다. 이 편향은 캘리브레이션을 통해 보정할 수 있으며, 본 연구의 Score Calibrator가 이 역할을 수행한다.

### 2.3.3 LLM-as-a-Judge의 교육 평가 적용 연구

LLM-as-a-Judge 패러다임을 교육 평가에 적용한 연구는 아직 초기 단계이다.

Mizumoto & Eguchi(2023)는 GPT-4를 영어 에세이 자동 채점에 적용하여, ASAP 데이터셋에서 인간 채점자와 QWK .70~.80의 일치도를 달성하였다. Yancey et al.(2023)은 LLM 기반 자동 단답형 채점(Short Answer Scoring)에서 유사한 수준의 성능을 보고하였다.

그러나 이들 연구는 LLM의 원점수를 직접 사용하거나 단순 선형 보정만을 적용하였으며, 본 연구에서 제안하는 **비선형 다단계 캘리브레이션**의 필요성을 충분히 다루지 못하였다. 또한, 한국어 에세이에 대한 LLM 채점 연구는 거의 부재하며, 이는 한국어 교육 평가 맥락에서의 LLM 활용 가능성이 아직 충분히 탐색되지 않았음을 의미한다.

---

## 2.4 점수 캘리브레이션과 후처리 최적화

### 2.4.1 점수 캘리브레이션의 이론

캘리브레이션(calibration)은 모델의 예측 점수를 실제 분포에 맞추어 보정하는 과정을 의미한다. 확률적 모델에서의 캘리브레이션은 "모델이 90%의 확신으로 예측한 사건이 실제로 90%의 확률로 발생하는가"로 정의되며(Guo et al., 2017), 이를 자동 채점에 적용하면 "모델이 2.5점을 부여한 에세이가 인간 전문가에 의해서도 2.5점 수준으로 평가되는가"로 해석된다.

LLM의 채점에서 캘리브레이션이 특히 중요한 이유는, LLM의 원점수가 인간 전문가의 점수 분포와 **체계적으로 상이한 패턴**을 보이기 때문이다. 구체적으로, LLM은 (1) 점수 범위를 좁게 사용하는 경향(range restriction), (2) 중간~상위 구간에 점수를 집중시키는 경향(central tendency), (3) 특정 루브릭 항목에서 일관된 과대/과소 평가 경향(systematic bias)을 보인다.

### 2.4.2 선형 캘리브레이션 방법

**선형 회귀 및 Ridge 회귀.** 선형 회귀는 가장 기본적인 캘리브레이션 방법으로, LLM 원점수와 전문가 점수 간의 선형 관계를 학습한다. Ridge 회귀(Hoerl & Kennard, 1970)는 L2 정규화를 추가하여 다중공선성 문제를 완화하고 과적합을 방지한다. 선형 방법의 장점은 해석 가능성이 높고, 소량 데이터에서 안정적이며, 과적합 위험이 낮다는 것이다. 단점은 LLM 원점수와 전문가 점수 간의 비선형 관계를 포착할 수 없다는 것이다.

### 2.4.3 비선형 캘리브레이션 방법

**그래디언트 부스팅(Gradient Boosting).** Friedman(2001)이 제안한 그래디언트 부스팅은 약한 학습기(주로 결정 트리)를 순차적으로 추가하면서 이전 모델의 잔차(residual)를 학습하는 앙상블 방법이다. XGBoost(Chen & Guestrin, 2016)는 이를 효율적으로 구현한 라이브러리로, 정규화, 결측값 처리, 병렬 처리 등의 기능을 제공하여 테이블러 데이터에서 최고 수준의 성능을 보인다.

XGBoost의 목적함수는 다음과 같이 정의된다(Chen & Guestrin, 2016):

$$\mathcal{L}^{(t)} = \sum_{i=1}^{n} l\!\left(y_i,\; \hat{y}_i^{(t-1)} + f_t(\mathbf{x}_i)\right) + \Omega(f_t)$$

여기서 $l$은 손실 함수, $f_t$는 $t$번째 라운드에 추가되는 약한 학습기(결정 트리), $\Omega(f_t)$는 정규화 항이다. 정규화 항은 다음과 같이 트리 복잡도를 제어한다:

$$\Omega(f) = \gamma T + \frac{1}{2}\lambda \sum_{j=1}^{T} w_j^{2}$$

여기서 $T$는 리프 노드의 수, $w_j$는 $j$번째 리프의 가중치, $\gamma$와 $\lambda$는 정규화 계수이다.

XGBoost가 자동 채점 캘리브레이션에 적합한 이유는 다음과 같다: (1) 비선형 사상(mapping) 함수를 학습할 수 있어, LLM 원점수와 전문가 점수 간의 복잡한 관계를 포착 가능하고, (2) 다차원 입력(LLM 점수, 세부항목, 텍스트 통계 등)의 상호작용을 자동으로 반영하며, (3) 내장된 정규화 기법으로 소규모 데이터셋에서의 과적합을 방지할 수 있다.

### 2.4.4 등온 회귀(Isotonic Regression)와 단조성 제약

캘리브레이션에서 중요한 원칙 중 하나는 **단조성(monotonicity)** 보장이다. 즉, LLM Raw Score가 높을수록 보정 후 점수도 높아야 한다는 자연스러운 제약이다. 등온 회귀(isotonic regression)는 이 제약을 직접 부과하는 비모수 보정 방법으로, 다음 최적화 문제를 푼다:

$$\min_{\hat{y}_1, \ldots, \hat{y}_n} \sum_{i=1}^{n} w_i \left( y_i - \hat{y}_i \right)^{2} \quad \text{subject to} \quad \hat{y}_1 \leq \hat{y}_2 \leq \cdots \leq \hat{y}_n$$

여기서 $w_i$는 관측치별 가중치이다. 이 제약 조건은 보정 함수 $g$가 단조 비감소(monotonically non-decreasing)임을 보장한다:

$$x_i \leq x_j \implies g(x_i) \leq g(x_j)$$

등온 회귀는 해석 가능성이 높고, 단조성을 엄격히 보장한다는 장점이 있으나, XGBoost와 같은 다변량 비선형 모델에 비해 입력 차원이 제한적이다(단일 변수 보정에 적합). 본 연구에서는 48개 다차원 입력을 활용하기 위해 XGBoost를 주 캘리브레이터로 채택하되, 분포 보정 단계에서 순위 기반 단조 사상(rank-based monotone mapping)을 통해 등온 회귀의 단조성 보장 원리를 간접적으로 반영한다.

---

### 2.4.5 분포 보정과 임계값 최적화

**분포 보정(Distribution Calibration).** 캘리브레이터의 연속 출력이 목표 분포와 상이한 형태를 보일 때, 순위 기반 분포 매핑(rank-based distribution mapping)을 통해 출력 분포를 목표 분포에 정렬하는 후처리 기법이다. 스무딩 파라미터(smoothing parameter λ)를 통해 원본 분포와 목표 분포 간의 보간(interpolation) 정도를 조절한다. 스무딩이 너무 약하면 과적합의 위험이, 너무 강하면 보정 효과가 미미해지므로 검증 데이터에서의 최적화가 필요하다.

**임계값 최적화(Threshold Optimization).** 연속 점수를 이산 점수(예: 0.5단위 7개 범주)로 변환할 때, 단순 반올림 대신 QWK를 직접 최대화하는 임계값을 탐색하는 기법이다. QWK는 이산 점수 간의 일치도를 측정하므로, 연속→이산 변환의 임계값 설정이 최종 QWK에 직접적 영향을 미친다. 격자 탐색(grid search), 미세 조정(fine-tuning), Nelder-Mead 최적화 등의 다단계 탐색 전략이 활용된다.

분포 보정과 임계값 최적화는 캘리브레이터의 학습 과정과 독립적인 **후처리(post-processing)** 단계로, 캘리브레이터가 포착하지 못한 분포 수준의 불일치를 추가로 보정하는 역할을 한다.

---

## 2.5 합성 데이터와 LLM 편향

### 2.5.1 합성 데이터의 활용

합성 데이터(synthetic data)는 실제 데이터의 통계적 특성을 모사하여 인위적으로 생성된 데이터를 의미한다(Jordon et al., 2022). LLM의 등장 이후, 합성 데이터 생성은 프롬프트 기반으로 대규모·다양한 텍스트를 저비용으로 생성할 수 있게 되면서 그 활용이 급증하였다.

교육 평가에서 합성 데이터의 활용은 주로 다음의 두 가지 맥락에서 이루어진다:

1. **학습 데이터 증강(Data Augmentation)**: 실제 라벨링 데이터가 부족할 때, 합성 데이터로 학습 데이터를 보충한다. SHL Labs의 Pseudo-labeling 기법이 이에 해당한다.
2. **품질 스펙트럼 생성**: 다양한 품질 수준의 응답을 의도적으로 생성하여, 채점 모델이 점수 범위 전체에서 변별력을 갖도록 한다. 본 연구의 합성 에세이 생성이 이에 해당한다.

### 2.5.2 자기 선호 편향과 순환 편향

LLM이 자신의 생성물을 평가할 때 발생하는 자기 선호 편향(self-preference bias)은 최근 활발히 연구되고 있는 주제이다.

Panickssery et al.(2024)은 GPT-4, Claude, Llama 등 주요 LLM에서 자기 선호 편향이 통계적으로 유의하게 존재함을 보고하였다. 구체적으로, 각 LLM은 자신이 생성한 텍스트를 다른 LLM이 생성한 텍스트보다 체계적으로 높게 평가하는 경향을 보였다.

Stureborg et al.(2024)은 이 편향이 LLM의 내부 표현(internal representation)에서의 유사성에 기인할 가능성을 제기하였다. 즉, LLM은 자신의 생성 패턴과 통계적으로 유사한 텍스트를 "더 좋은 텍스트"로 인식하는 경향이 있다는 것이다.

이러한 자기 선호 편향이 교육 평가에서 합성 데이터와 결합할 때, **순환 편향(circular bias)**이 발생한다. LLM이 생성한 합성 에세이를 동일 LLM(또는 동일 계열 모델)이 채점하면, 자기 선호 편향에 의해 체계적으로 관대한 점수가 부여되며, 이 편향된 pseudo-label이 캘리브레이터 학습에 사용될 때 모델의 예측 정확도가 저하되는 것이다.

### 2.5.3 순환 편향의 진단

기존 연구는 자기 선호 편향의 **존재를 확인**하는 데 초점을 맞추었을 뿐, 이를 특정 평가 맥락에서 **정량화하는 방법론**은 충분히 발전하지 않았다. 본 연구에서는 합성 에세이를 캘리브레이터 학습에 추가할 때의 성능 변화를 직접 측정하는 접근을 채택한다:

$$\Delta_{\text{bias}} = \text{QWK}_{\text{with\_synthetic}} - \text{QWK}_{\text{without\_synthetic}}$$

$\Delta_{\text{bias}} < 0$이면 합성 데이터가 학습에 해로운 것으로 판단하며, 이는 순환 편향이 실질적 위해를 초래함을 의미한다. 이 접근은 편향의 존재를 간접적으로 확인하는 것이지만, 실용적 관점에서 "합성 데이터를 사용해야 하는가"라는 의사결정에 직접적 정보를 제공한다는 장점이 있다.

---

## 2.6 앙상블 학습과 정규화

### 2.6.1 앙상블 학습의 이론적 기초

앙상블 학습(ensemble learning)은 복수의 기본 모델(base learner)을 결합하여 단일 모델보다 우수한 예측 성능을 달성하는 방법론이다(Dietterich, 2000). 앙상블의 효과는 **편향-분산 분해(bias-variance decomposition)** 프레임워크로 설명된다(Geman et al., 1992):

- **편향(bias)**: 모델이 학습 데이터의 참 패턴을 포착하지 못하여 발생하는 체계적 오차
- **분산(variance)**: 학습 데이터의 미세한 변화에 모델 예측이 민감하게 변동하는 정도

단일 모델에서 편향과 분산은 흔히 트레이드오프 관계에 있다. 복잡한 모델(예: 깊은 트리)은 낮은 편향과 높은 분산을, 단순한 모델(예: 얕은 트리)은 높은 편향과 낮은 분산을 가진다. 앙상블은 이 트레이드오프를 완화하여, 낮은 편향과 낮은 분산을 동시에 추구한다.

### 2.6.2 가중 앙상블(Weighted Ensemble)

가중 앙상블은 복수 모델의 예측을 가중 평균으로 결합하는 방법이다:

$$\hat{y}_{\text{ensemble}} = \sum_{i=1}^{M} w_i \cdot \hat{y}_i, \quad \sum_{i=1}^{M} w_i = 1$$

여기서 $M$은 기본 모델의 수, $w_i$는 $i$번째 모델의 가중치, $\hat{y}_i$는 $i$번째 모델의 예측값이다.

서로 다른 정규화 강도를 가진 모델을 결합하면, **편향이 낮은 모델**(약한 정규화, 학습 데이터에 정밀하게 적합)과 **분산이 낮은 모델**(강한 정규화, 학습 데이터 변동에 둔감)의 장점을 결합할 수 있다. 가중치의 최적화는 검증 데이터에서의 성능을 기준으로 격자 탐색(grid search) 등으로 수행한다.

Shermis & Burstein(2013)은 자동 채점 분야에서 단일 최적 모델보다 상호 보완적 모델의 앙상블이 더 안정적이고 우수한 성능을 보인다는 것을 관찰한 바 있다.

### 2.6.3 정규화를 통한 과적합 통제

과적합(overfitting)은 모델이 학습 데이터의 노이즈까지 학습하여, 새로운 데이터에 대한 일반화 성능이 저하되는 현상이다. 특히 학습 데이터 규모가 제한적인 경우 과적합의 위험이 증가한다.

XGBoost에서 활용되는 주요 정규화 기법은 다음과 같다:

- **트리 깊이 제한(max_depth)**: 결정 트리의 최대 깊이를 제한하여 과도한 복잡도를 방지
- **L1 정규화(reg_alpha)**: 불필요한 특징의 가중치를 0으로 수축하여 특징 선택 효과
- **L2 정규화(reg_lambda)**: 모든 가중치의 크기를 제한하여 모델의 복잡도를 전반적으로 감소
- **최소 자식 가중치(min_child_weight)**: 리프 노드에 필요한 최소 인스턴스 수를 설정하여, 소수 데이터에 과적합되는 분할을 방지
- **조기 종료(early stopping)**: 검증 세트의 성능이 악화되기 시작하면 학습을 중단

이러한 정규화 기법의 효과는 학습곡선(learning curve) 분석을 통해 검증할 수 있다. Train RMSE와 Val RMSE의 간극(gap)이 정규화 강도에 따라 어떻게 변화하는지를 관찰함으로써, 과적합의 정도와 정규화의 적절성을 진단한다.

---

## 2.7 선행연구의 종합과 본 연구의 위치

### 2.7.1 선행연구의 한계 종합

이상의 선행연구 검토를 통해 식별된 연구 공백은 [표 2-2]와 같다.

[표 2-2] 선행연구의 한계와 본 연구의 대응

| 연구 공백 | 관련 선행연구 | 한계 | 본 연구의 대응 |
|---|---|---|---|
| **LLM 원점수의 비선형 캘리브레이션** | Mizumoto & Eguchi (단순 보정) | LLM 원점수 직접 사용 또는 단일 단계 선형 보정에 한정 | 비선형 캘리브레이션(XGBoost) + 분포 보정 + 임계값 최적화의 다단계 파이프라인 |
| **한국어 에세이의 LLM 자동채점** | ASAP (영어), SHL Labs (영어) | 영어 에세이에 한정; 한국어 검증 부재 | AI-Hub 한국어 에세이 5,240편 대상 체계적 검증 |
| **LLM 순환 편향의 교육 평가 맥락 정량화** | Panickssery et al. (존재 확인) | 정량화 방법론 부재; 교육 평가 맥락 미적용 | Δ_bias 지표를 통한 순환 편향의 실질적 영향 측정 |
| **캘리브레이션 성능 상한의 결정 요인** | 기존 AES 연구 (단일 QWK 보고) | 성능 상한의 구조적 결정 요인 분석 부재 | LLM Raw Score 상관 및 점수 분포 분산이 성능 상한을 결정함을 실증 |
| **다차원 에세이 채점의 카테고리별 차등 성능** | 기존 연구 (전체 QWK만 보고) | 루브릭 차원별 성능 분리 분석 부재 | 표현·구성·내용별 QWK 분리 보고 및 차등 활용 전략 제시 |

### 2.7.2 본 연구의 이론적 위치

본 연구는 [그림 2-1]과 같이, 에세이 자동 채점(AES), LLM-as-a-Judge, 점수 캘리브레이션, 교육 평가론의 네 분야가 교차하는 지점에 위치한다.

```
┌────────────────────────────────────────────────────────┐
│              본 연구의 이론적 위치 [그림 2-1]            │
├────────────────────────────────────────────────────────┤
│                                                         │
│          에세이 자동 채점 (AES)                          │
│          ┌──────────────┐                               │
│          │              │                               │
│    LLM-  │   ┌────────┐ │  점수 캘리브레이션             │
│    as-a- │   │ 본 연구 │ │  (Calibration &              │
│    Judge │   │        │ │   Post-processing)            │
│          │   └────────┘ │                               │
│          │              │                               │
│          └──────────────┘                               │
│          교육 평가론                                     │
│          (에세이 평가, 루브릭, IRR)                      │
│                                                         │
│  본 연구의 독자적 기여 영역:                             │
│  ① LLM 기반 다단계 캘리브레이션 에세이 자동채점 파이프라인│
│  ② LLM Raw Score와 전문가 점수 간 비선형 관계의 실증     │
│  ③ 합성 에세이 순환 편향의 정량적 진단                   │
│  ④ 캘리브레이션 성능 상한의 구조적 결정 요인 분석        │
│                                                         │
└────────────────────────────────────────────────────────┘
```

본 연구는 이 교차 영역에서, 기존에 독립적으로 발전해온 네 분야의 이론과 기술을 통합하여 새로운 유형의 자동 평가 시스템 — LLM 기반 다단계 캘리브레이션 에세이 자동채점 파이프라인 — 을 제안한다. 이 시스템의 설계와 검증을 통해, 제1장에서 제기한 세 가지 연구 질문에 대한 실증적 답변을 도출하는 것이 본 연구의 궁극적 목적이다.

---

# 제3장 연구방법

## 3.1 연구 설계 개관

### 3.1.1 연구의 목적과 범위

본 연구는 LLM-as-a-Judge 패러다임 기반의 다단계 캘리브레이션 자동채점 파이프라인을 설계, 구현 및 실증 검증하는 것을 목적으로 한다. 구체적으로, AI-Hub 에세이 평가 데이터를 활용하여 LLM Raw Score를 전문가 수준 점수로 보정하는 Score Calibrator를 개발하고, 합성 에세이 기반 순환 편향 진단 및 후처리 최적화를 통해 최종 성능을 확보한다.

**본 연구의 범위는 에세이(문어) 평가 도메인으로 한정한다.** 구술(구어) 평가로의 확장은 본 연구에서 확립된 캘리브레이션 방법론과 성능 베이스라인을 기반으로 후속 연구에서 수행한다.

### 3.1.2 연구 질문

**RQ1.** LLM 기반 다단계 캘리브레이션 파이프라인은 에세이 평가에서 인간 평가자 수준의 채점 일치도(QWK ≥ 0.63)와 정확도(RMSE ≤ 0.80)를 달성할 수 있는가?

**RQ2.** 범용 Score Calibrator의 최적 모델 구조 및 입력 특징 조합은 무엇이며, 캘리브레이션 전후의 성능 향상 폭은 어느 정도인가?

**RQ3.** 합성 에세이 기반 학습은 Score Calibrator 대비 추가적인 성능 향상을 제공하는가? 그리고 합성 데이터 활용 시 순환 편향(circular bias)은 어느 정도이며, 실제 성능에 어떤 영향을 미치는가?

### 3.1.3 성능 목표

| 지표 | 목표치 | 벤치마크 근거 | 비중 |
|---|---|---|---|
| **QWK** | ≥ 0.63 | Tutorus Labs (0.6227), SHL Labs (0.659) | 50% |
| **RMSE** | ≤ 0.80 | Tutorus Labs (0.8381), SHL Labs (0.623) | 50% |

---

## 3.2 현황 진단 및 핵심 과제

### 3.2.1 완료된 작업

| 작업 | 결과 | 비고 |
|---|---|---|
| AI-Hub 에세이 데이터 수집·전처리 | 5,240건 (11개 루브릭, 3명 평가자 평균) | 0~3점 척도 |
| 데이터 분할 (70/15/15, 층화) | Train 3,668 / Val 786 / Test 786 | grade_level 기준 |
| GPT-4o-mini LLM Raw Rating | Train 3,668건 + Val 786건 완료 | 파싱 성공률 100% |

### 3.2.2 진단된 핵심 문제

**(1) 점수 척도 불일치.** 전문가 점수는 0~3점 척도인 반면, LLM 프롬프트는 0~10점 척도로 채점을 지시하여 체계적 스케일 불일치가 발생함. LLM 총점 중 10점 초과 이상치가 Train 12건(0.3%)에서 관측됨(하위 점수 합산 오류 추정).

**(2) 극히 낮은 Raw Score 상관관계.** LLM Raw Score와 전문가 점수 간 Pearson 상관이 전 카테고리에서 매우 낮음.

| 카테고리 | Train r | Val r |
|---|---|---|
| 표현 | 0.319 | 0.325 |
| 구성 | 0.161 | 0.191 |
| 내용 | **0.059** | **0.095** |
| 총점 | 0.179 | 0.195 |

**(3) 현재 베이스라인 성능.** LLM Raw Score를 선형 스케일링(0~10 → 0~3)하여 측정한 현재 성능은 QWK=0.09~0.12, RMSE=0.86~0.88로, 목표 대비 현저히 부족함.

**(4) 모델 선택 문제.** 현재 gpt-4o-mini를 사용 중이며, gpt-4o 대비 채점 능력이 제한적일 수 있음. Raw Score의 신호 품질이 캘리브레이션 성능의 상한을 결정하므로, LLM 모델 선택이 최종 성능에 미치는 영향을 검증해야 함.

**(5) confidence 변별력 부족.** LLM confidence의 범위가 0.70~0.90으로 극히 좁아(std=0.03), 캘리브레이션 입력 특징으로서의 변별력이 제한적임.

---

## 3.3 시스템 아키텍처 (에세이 기반)

```
┌──────────────────────────────────────────────────────────────┐
│           에세이 자동채점 파이프라인                            │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  [1] 에세이 텍스트 입력                                       │
│       │                                                       │
│  [2] LLM Raw Rater (GPT-4o, 구조화 JSON 채점)                │
│       ├─ 표현 점수 (0~3) + 세부항목 3개 + confidence          │
│       ├─ 구성 점수 (0~3) + 세부항목 5개 + confidence          │
│       ├─ 내용 점수 (0~3) + 세부항목 3개 + confidence          │
│       └─ 총점 (0~3) + confidence                              │
│       │                                                       │
│  [3] Score Calibrator (XGBoost 앙상블)                        │
│       ├─ 입력: LLM 점수 + 세부항목 + 텍스트 통계 (48개)      │
│       └─ 출력: 보정된 4개 루브릭 연속 점수                    │
│       │                                                       │
│  [4] 후처리 최적화                                            │
│       ├─ 분포 보정 (순위 기반 분포 매핑, smoothing)           │
│       └─ 임계값 최적화 (QWK 직접 최대화)                     │
│       │                                                       │
│  [5] 최종 이산 점수 산출 (0.5단위, 7개 범주)                 │
│                                                               │
└──────────────────────────────────────────────────────────────┘
```

---

## 3.4 실험 계획

전체 실험은 **9단계(E0~E8)**로 구성되며, 순차적으로 진행한다. 각 단계의 결과는 후속 단계의 의사결정에 반영된다. 실험 과정에서 중간 결과에 따라 계획이 조정될 수 있으며, 특히 E4~E6의 합성 데이터 경로는 E3 결과에 따라 축소 또는 확대된다.

```
E0 ──→ E1 ──→ E2 ──→ E3 ──→ E4 ──→ E6 ──→ E7 ──→ E8
준비     Raw    1단계   1단계   합성    후처리   최종    학습곡선
완결     최적화  학습    평가    에세이  최적화   평가    분석
                         │                │
                         └─ 미달 시 → E1   └─ E5(교육자 라벨링)는
                            으로 회귀        E4 결과에 따라 수행 여부 결정
```

---

### E0. 데이터 준비 완결 및 기초 분석

**목적.** 실험의 전제 조건을 확보하고, Raw Score 베이스라인을 확립한다.

**수행 내용.**

| 번호 | 작업 | 상세 |
|---|---|---|
| E0-1 | Test 세트 LLM Raw Rating | 786건에 대해 GPT-4o-mini 채점 실행 (Train/Val과 동일 설정) |
| E0-2 | 이상치 처리 | LLM 총점 > 10 이상치를 클리핑 처리 |
| E0-3 | Raw Score 베이스라인 측정 | Train/Val/Test 전체에 대해 선형 스케일링 후 QWK/RMSE 산출 |
| E0-4 | 특징 엔지니어링 준비 | 텍스트 통계(글자수, 단어수, 문장수, TTR 등) 산출 |

**산출물.**
- Test 세트 채점 결과
- Raw Score 베이스라인 성능표 (QWK/RMSE, 카테고리별·전체)
- 텍스트 통계 특징의 기술통계 및 전문가 점수와의 단변량 상관분석 결과

---

### E1. LLM Raw Rater 최적화

**목적.** 캘리브레이션의 입력 신호 품질을 극대화하여 Score Calibrator의 성능 상한을 높인다.

**배경.** 현재 Raw Score의 상관(총점 r=0.195)이 매우 낮아, 캘리브레이션만으로 QWK 0.63을 달성하기 어려울 수 있다. Raw Score의 신호 품질이 최종 성능의 상한을 결정하므로, 캘리브레이션에 앞서 Raw Rater 자체의 최적화가 선행되어야 한다.

**수행 내용.**

#### E1-1. 프롬프트 척도 정렬

현재 프롬프트는 0~10점 척도를 지시하나, 전문가 점수는 0~3점 척도이다. 0~3점 척도로 정렬하여 전문가 척도와 직접 대응시킨다.

#### E1-2. LLM 모델 비교

| 모델 | 비용 (1,000건 기준) | 기대 성능 |
|---|---|---|
| gpt-4o-mini (현행) | 낮음 | 베이스라인 |
| gpt-4o | 중간 | Raw Score 향상 기대 |

- **Val 세트 786건 전체**로 다중 조건 비교 실험을 수행하고, gpt-4o-mini 대비 Pearson r의 향상 폭을 측정한다.
- 비용 대비 성능 향상이 유의미하면 gpt-4o로 전체 데이터를 재채점한다.

#### E1-3. 프롬프트 상세화 (11개 세부항목)

채점 루브릭을 AI-Hub 데이터의 실제 평가 기준에 정밀하게 정렬한다:

- **표현**: 문법(grammar), 어휘 선택(word_choice), 문장 표현(sentence_expression) — 3개 세부항목 명시
- **구성**: 문단 연결(paragraph_connection), 문단 구조(paragraph_structure), 일관성(consistency), 분량(length), 전체 구성(overall_structure) — 5개 세부항목 명시
- **내용**: 주제 명료성(topic_clarity), 창의성(creativity), 프롬프트 이해도(prompt_comprehension) — 3개 세부항목 명시

LLM에게 3개 카테고리 점수뿐 아니라 **11개 세부항목 점수**를 함께 출력하도록 프롬프트를 확장하여, 캘리브레이터의 입력 특징 차원을 확대한다.

**산출물.**
- 조건별(모델 × 척도 × 세부항목) 상관 비교표
- 최적 프롬프트 + 최적 모델 조합 결정
- 전체 데이터 재채점 결과 (최적 조건으로)

**진행/중단 판단 기준.**

| 최적 조건의 총점 Pearson r | 판단 | 조치 |
|---|---|---|
| r ≥ 0.40 | 양호 | E2로 진행 |
| 0.25 ≤ r < 0.40 | 보통 | E2 진행하되 목표 달성 위험 인식 |
| r < 0.25 | 부족 | 프롬프트 추가 개선 또는 다른 LLM(Claude 등) 탐색 |

---

### E2. Score Calibrator 학습

**목적.** LLM Raw Score의 체계적 편향을 제거하고, 전문가 점수 스케일로 정렬하는 Score Calibrator를 학습한다.

#### E2-1. 입력 특징 설계

E1의 최적화 결과에 따라 입력 특징을 최대한 확대한다. E1에서 11개 세부항목 점수가 유효한 경우 이를 포함하며, 텍스트 통계 특징도 추가하여 캘리브레이터가 활용할 수 있는 정보를 극대화한다.

[표 3-1] Score Calibrator 입력 특징 명세 (E1 결과 반영 후 최종)

| 범주 | 특징 수 | 설명 |
|------|---------|------|
| 텍스트 통계 (TEXT_F) | 20 | 글자수, 단어수, 문장수, 평균문장길이, 어휘다양도(TTR) 등 |
| 로그 변환 (LOG_F) | 3 | log(글자수), log(단어수), log(문장수) |
| GPT-4o 점수 (GPT4O_F) | 7 | 표현/구성/내용/총점/신뢰도/점수표준편차/점수범위 |
| 세부항목 (SUB_F) | 11 | 문법, 어휘선택, 문장표현, 문단연결 등 11개 |
| 학년 (GRADE_F) | 6 | 6개 학년 원핫 인코딩 |
| 추가 (EXTRA_F) | 1 | 학년별 단어수 z점수 |
| **합계** | **48** | |

*주. E1에서 구 LLM(GPT-4o-mini) 점수(OLD_F)가 GPT-4o 점수와의 비일관성으로 노이즈를 유발할 가능성이 있으므로, 진단 실험(E7)에서 OLD_F의 포함/제거를 검증한다.*

#### E2-2. 모델 학습

**기본 모델: Ridge 회귀 (4개 독립 모델).**

4개 루브릭 항목(표현, 구성, 내용, 총점)에 대해 각각 독립적인 Ridge 회귀 모델을 학습한다.

**하이퍼파라미터.**
- 정규화 계수 α: [0.001, 0.01, 0.1, 1.0, 10.0, 100.0] 중 5-fold CV로 탐색
- 특징 정규화: StandardScaler 적용 (평균 0, 분산 1)

#### E2-3. 대안 모델 탐색

Ridge 회귀가 목표 성능에 미달할 경우, 비선형 모델 및 앙상블 구성을 포함한 대안을 탐색한다:

| 우선순위 | 모델 | 근거 | 탐색 조건 |
|---|---|---|---|
| 1순위 | Ridge 회귀 (기본) | 해석 가능성 높음, 소량 데이터에 안정적 | 기본 적용 |
| 2순위 | XGBoost (단일 및 앙상블) | 비선형 관계 포착, 특징 상호작용 학습 | Ridge QWK < 0.50 |
| 3순위 | XGBoost 다중 구성 앙상블 | 편향-분산 트레이드오프 최적화 | 단일 XGBoost 대비 개선 여부 |

*주. XGBoost 앙상블의 경우, 정규화 강도가 다른 복수 구성의 가중 결합을 통해 단일 모델 대비 일반화 성능 향상을 시도한다.*

**산출물.**
- 최적 모델 (Ridge 또는 XGBoost 앙상블)
- 5-fold CV 결과 (하이퍼파라미터별 QWK/RMSE)
- 특징 중요도 분석표
- 대안 모델 비교표

---

### E3. Score Calibrator 성능 평가

**목적.** 캘리브레이션의 성능을 정량적으로 측정하고, 목표 대비 달성도를 판단한다.

#### E3-1. Test 세트 최종 평가

Train에서 학습된 최적 모델을 **Test 세트(786건)**에 적용하여, 다음 지표를 산출한다:

| 지표 | 산출 대상 | 보고 형식 |
|---|---|---|
| QWK | 표현, 구성, 내용, 총점 (4개) | 카테고리별 + 전체 |
| RMSE | 표현, 구성, 내용, 총점 (4개) | 카테고리별 + 전체 |
| Pearson r | 표현, 구성, 내용, 총점 (4개) | 보조 참고 지표 |

#### E3-2. 성능 향상 분석 (Before/After)

캘리브레이션 전후의 성능 변화를 정량화한다:

$$\Delta_{\text{QWK}} = \text{QWK}_{\text{calibrated}} - \text{QWK}_{\text{raw}}$$

$$\Delta_{\text{RMSE}} = \text{RMSE}_{\text{raw}} - \text{RMSE}_{\text{calibrated}} \quad (\text{양수면 개선})$$

#### E3-3. 다차원 분석

전체 평균 성능만 보고하면 하위 집단 간 차이가 은폐될 수 있다. 다음 차원에서 성능을 분리 보고한다:

**(1) 학년별 분석.** 초등 6학년, 중등 1~2학년, 고등 1~3학년별로 QWK/RMSE를 분리 산출. 특히 학년별 점수 분산이 QWK에 미치는 영향을 분석한다.

**(2) 루브릭별 분석.** 표현, 구성, 내용 각각의 성능을 비교하여, 어떤 평가 차원에서 자동 채점이 가장 효과적인지 파악.

**진행/중단 판단 기준.**

| Test 세트 성능 | 판단 | 조치 |
|---|---|---|
| QWK ≥ 0.63 **그리고** RMSE ≤ 0.80 | **목표 달성** | E4로 진행 (합성 데이터로 추가 검증) |
| QWK ≥ 0.50 **그리고** RMSE ≤ 0.90 | 근접 | E2-3 대안 모델 탐색 및 후처리 최적화(E6) 진행 |
| QWK < 0.50 | 미달 | E1으로 회귀하여 Raw Score 품질 개선 |

**산출물.**
- 캘리브레이션 성능 보고서 (카테고리별, 학년별)
- Before/After 비교표

---

### E4. 합성 에세이 생성 및 순환 편향 진단

**목적.** LLM을 활용한 합성 에세이를 생성하고, 이를 캘리브레이터 학습에 추가할 때의 순환 편향(circular bias) 효과를 진단한다.

#### E4-1. 합성 에세이 생성

6개 학년 도메인별로, GPT-4o를 사용하여 5개 품질 레벨(A~E)의 합성 에세이를 생성하고 동일 모델로 채점한다.

| 레벨 | 기대 점수 범위 | 특성 |
|---|---|---|
| A (우수) | 2.5~3.0 | 핵심 요소 완전 포함, 논리적 구성 |
| B (양호) | 2.0~2.5 | 대부분 포함, 일부 비약 |
| C (보통) | 1.5~2.0 | 부분 포함, 설명 불충분 |
| D (미흡) | 1.0~1.5 | 소수 언급, 구성 부족 |
| E (부족) | 0.0~1.0 | 미언급, 관련 없는 내용 |

- 도메인당 **100편** (5 레벨 × 20편), 총 **600편** 목표
- 합성 에세이에 불완전 문장, 구어체 표현을 포함하여 실제 학생 응답의 특성을 반영

#### E4-2. 순환 편향 진단

합성 에세이의 pseudo-label(LLM 자체 채점 점수)을 캘리브레이터 학습에 추가할 때의 성능 변화를 측정하여, 순환 편향의 실질적 영향을 진단한다:

$$\Delta_{\text{bias}} = \text{QWK}_{\text{with\_synthetic}} - \text{QWK}_{\text{without\_synthetic}}$$

$\Delta_{\text{bias}} < 0$이면 합성 데이터가 학습에 해로운 것으로 판단하고, E5(교육자 골드 라벨링) 없이는 합성 데이터를 사용하지 않는다.

#### E4-3. 교육자 골드 라벨링 수행 여부 결정

E4-2의 결과에 따라, 교육자 골드 라벨링(E5) 수행 여부를 결정한다:

| E4-2 결과 | 판단 | 조치 |
|---|---|---|
| Δ_bias > 0 (합성 데이터 유익) | 추가 학습 가치 있음 | E5 교육자 라벨링 진행 |
| Δ_bias ≈ 0 (효과 미미) | 추가 학습 불필요 | E5 건너뛰고 E6으로 |
| **Δ_bias < 0 (합성 데이터 해로움)** | **순환 편향 확인** | **E5 건너뛰고 E6으로, RQ3 답변에 반영** |

**산출물.**
- 합성 에세이 데이터셋 (도메인당 100편, 총 600편)
- 순환 편향 진단 결과 (Δ_bias)
- E5 수행 여부 결정 및 근거

---

### E5. 교육자 골드 라벨링 (조건부 수행)

**목적.** E4에서 합성 데이터의 추가 학습 가치가 확인된 경우, 전문가 점수를 확보하여 순환 편향을 통제한다.

*주. E4-3의 판단 결과 합성 데이터 추가가 해롭거나 무효한 것으로 확인될 경우, 본 단계는 수행하지 않으며 그 사유를 보고한다.*

#### E5-1. 이중 라벨링 프로토콜

| 프로토콜 | 비율 | 방법 | 목적 |
|---|---|---|---|
| A: 블라인드 | 전체의 20% | LLM 사전 점수 미제시 | 앵커링 효과 차단, 순수 판단 확보 |
| B: 앵커링 | 전체의 80% | LLM 사전 점수 기본값 제시 | 라벨링 효율 향상 |

#### E5-2. 순환 편향 지수(CBI) 정량 측정

$$\text{CBI} = \overline{(S_{\text{synth}} - G_{\text{synth}})} - \overline{(S_{\text{real}} - G_{\text{real}})}$$

여기서 $S$는 시스템(LLM) 점수, $G$는 골드(전문가) 점수이다. CBI가 양수이면 합성 에세이에 대한 체계적 과대 채점(순환 편향)을 의미한다.

| Cohen's d | 판단 | 조치 |
|---|---|---|
| |d| < 0.3 | 수용 가능 | 그대로 진행 |
| 0.3 ≤ |d| < 0.5 | 주의 | CBI 보정값 적용 |
| |d| ≥ 0.5 | 심각 | 교차 LLM 채점 적용 |

**산출물.**
- 교육자 골드 라벨이 포함된 합성 에세이 데이터 (E5 수행 시)
- CBI 측정 결과 보고서 (E5 수행 시)
- E5 미수행 시: 미수행 사유 및 E4 순환 편향 진단 결과로 RQ3 답변

---

### E6. 후처리 최적화

**목적.** Score Calibrator의 출력을 후처리하여 최종 QWK를 극대화한다.

#### E6-1. 분포 보정 (Distribution Calibration)

XGBoost 예측값의 분포가 전문가 점수 분포와 체계적으로 상이할 수 있으므로, **순위 기반 분포 보정**을 적용한다:

$$\text{cal}(\hat{y}) = (1 - \lambda) \cdot F_{\text{train}}^{-1}\!\left(\text{rank}(\hat{y})\right) + \lambda \cdot \hat{y}$$

여기서 $F_{\text{train}}^{-1}$은 학습 데이터 점수 분포의 역누적분포함수(inverse CDF)이고, $\lambda \in [0, 1]$는 smoothing 파라미터이다. $\lambda = 0$이면 완전한 분포 매핑, $\lambda = 1$이면 보정 없음을 의미한다. 카테고리별 최적 $\lambda$는 Val 세트에서의 그리드 탐색으로 결정한다.

#### E6-2. 임계값 최적화 (Threshold Optimization)

연속형 예측값을 0.5단위 이산 점수(7개 범주)로 변환하는 임계값을 QWK를 직접 최대화하도록 최적화한다. 3단계 절차를 사용한다:
1. 전역 오프셋 그리드 탐색
2. 개별 임계값 미세 조정
3. Nelder-Mead 수치 최적화

#### E6-3. 후처리 효과 측정

분포 보정과 임계값 최적화 전후의 성능 변화를 정량화한다:

$$\Delta_{\text{QWK,postproc}} = \text{QWK}_{\text{optimized}} - \text{QWK}_{\text{standard}}$$

**산출물.**
- 카테고리별 최적 smoothing 파라미터 (λ)
- 최적 임계값 세트
- 후처리 전후 성능 비교표

---

### E7. 최종 통합 평가 및 최적화

**목적.** 전체 파이프라인의 최종 성능을 측정하고, 성능 목표 달성 여부를 판정한다. 필요 시 체계적 최적화 실험 시리즈를 수행한다.

#### E7-1. 최종 성능 측정

전체 파이프라인(LLM Raw Rating → Score Calibrator → 분포 보정 → 임계값 최적화)을 Test 세트에 적용하여 최종 QWK와 RMSE를 산출한다.

#### E7-2. 목표 달성 판정

| 결과 | QWK | RMSE | 판정 |
|---|---|---|---|
| 목표 달성 | ≥ 0.63 | ≤ 0.80 | 성능지표 충족 |
| 부분 달성 | ≥ 0.55 | ≤ 0.90 | 추가 최적화 시리즈 수행 |
| 미달 | < 0.55 | > 0.90 | 근본 원인 분석 및 대안 제시 |

#### E7-3. 최적화 실험 시리즈 (부분 달성 시)

목표에 근접하나 미달인 경우, 다음의 체계적 최적화를 수행한다:

- **진단 실험**: 입력 특징 그룹별 기여도 분석 (OLD_F 제거 효과 등)
- **앙상블 다양화**: 정규화 강도, 트리 깊이 등 하이퍼파라미터 다양성 확보
- **다중 시드 평균**: 5~20개 시드로 예측 안정화
- **성능 수렴 확인**: 독립 실험 4개 이상에서 QWK 수렴 여부 확인

#### E7-4. 단계별 기여도 분석

각 단계가 최종 성능에 기여한 정도를 분해하여 보고한다:

```
[Raw Score] ──(Δ1)──→ [LLM 최적화] ──(Δ2)──→ [캘리브레이션] ──(Δ3)──→ [앙상블+정규화] ──(Δ4)──→ [후처리] = [최종]
```

**산출물.**
- 최종 성능 보고서 (QWK/RMSE, 카테고리별, 학년별)
- 단계별 기여도 분석표
- (부분 달성 시) 최적화 시리즈 결과 및 성능 수렴 분석

---

### E8. 학습곡선 분석

**목적.** Score Calibrator의 학습 안정성과 과적합 여부를 진단하고, 모델 구성별 학습 역학(learning dynamics)을 비교한다.

**수행 내용.**

Train 세트(3,668건)와 Val 세트(786건)를 분리하여 XGBoost의 eval_set으로 설정하고, 500 라운드 동안의 Train/Val RMSE를 추적한다. 모든 모델 구성(정상 정규화, 강한 정규화) × 모든 채점 영역(표현, 구성, 내용, 총점)에 대해 학습곡선을 기록한다.

**분석 항목.**

| 항목 | 측정 방법 | 판정 기준 |
|---|---|---|
| 과적합 여부 | 최적 라운드에서 최종 라운드까지의 Val RMSE 열화 | 열화 < 0.005이면 STABLE |
| Train-Val Gap | Train RMSE와 Val RMSE의 차이 | Gap이 작을수록 일반화 양호 |
| 정규화 효과 | 구성 간 Gap 비교 | 강한 정규화가 Gap을 유의하게 줄이는지 |
| 최적 라운드 | Val RMSE가 최소인 라운드 | 500 라운드가 충분한지 확인 |

**산출물.**
- 4개 채점영역별 학습곡선 그래프 (Train vs Val RMSE)
- 과적합 Gap 추이 그래프
- 학습곡선 요약 표 (Config × Category × 지표)

---

## 3.5 평가 지표 상세

### 3.5.1 QWK (Quadratic Weighted Kappa)

시스템 점수와 전문가 점수 간의 순서적 일치도를 측정한다. 연속형 점수를 0.5 단위로 반올림한 후 산출한다.

$$w_{ij} = \frac{(i - j)^{2}}{(k - 1)^{2}}$$

$$\text{QWK} = 1 - \frac{\displaystyle\sum_{i,j} w_{ij} \cdot O_{ij}}{\displaystyle\sum_{i,j} w_{ij} \cdot E_{ij}}$$

여기서 $O_{ij}$는 관찰 빈도 행렬(observed frequency matrix), $E_{ij}$는 기대 빈도 행렬(expected frequency matrix), $k$는 점수 범주의 수이다.

QWK ≥ 0.61은 교육 평가 분야에서 "실질적 일치(substantial agreement)"로 해석된다(Landis & Koch, 1977).

### 3.5.2 RMSE (Root Mean Square Error)

시스템 점수와 전문가 점수 간의 절대적 오차를 측정한다.

$$\text{RMSE} = \sqrt{\frac{1}{n} \sum_{i=1}^{n} \left( \hat{y}_i - y_i \right)^{2}}$$

여기서 $\hat{y}_i$는 시스템 예측 점수, $y_i$는 전문가 점수, $n$은 표본 수이다.

### 3.5.3 QWK 산출 시 점수 이산화 방법

AI-Hub 데이터의 전문가 점수는 3명 평가자의 평균으로 연속값(예: 2.333)이다. QWK 산출을 위해 **0.5단위 반올림**($\text{round}(\text{score} \times 2) / 2 \to \{0, 0.5, 1.0, \ldots, 3.0\}$, 7개 범주)을 적용한다. 추가로 표준 반올림(Standard QWK)과 임계값 최적화 후 반올림(Optimized QWK)을 모두 보고하여, 후처리 최적화의 효과를 정량화한다.

---

## 3.6 실험 일정 요약

| 단계 | 실험 내용 | 데이터 | 핵심 산출물 |
|---|---|---|---|
| **E0** | 데이터 준비 완결 | Test 786건 | Raw 베이스라인 성능표 |
| **E1** | LLM Raw Rater 최적화 | Val 786건 | 최적 프롬프트 + 모델 + 재채점 |
| **E2** | Score Calibrator 학습 | Train 3,668건 | 최적 모델 (Ridge → XGBoost 앙상블) |
| **E3** | Score Calibrator 평가 | Test 786건 | QWK/RMSE + 학년별·카테고리별 분석 |
| **E4** | 합성 에세이 생성·순환 편향 진단 | LLM 생성 600편 | 합성 데이터 + 순환 편향 Δ_bias |
| **E5** | 교육자 골드 라벨링 (조건부) | E4 산출물 | CBI 측정 (E4 결과에 따라 수행) |
| **E6** | 후처리 최적화 | Val 786건 | 분포 보정 + 임계값 최적화 |
| **E7** | 최종 통합 평가 + 최적화 시리즈 | Test 786건 | 최종 QWK/RMSE + 단계별 기여도 |
| **E8** | 학습곡선 분석 | Train/Val 분리 | 과적합 진단 + 정규화 효과 분석 |

---

## 3.7 연구의 타당성 확보

### 3.7.1 내적 타당도

| 위협 요인 | 통제 전략 | 관련 실험 |
|---|---|---|
| 순환 편향 | 합성 데이터 추가 시 성능 변화 진단 + 조건부 교차 LLM 전략 | E4, E5 |
| 데이터 누수 | Train/Val/Test 엄격 분리, 학년 기준 층화 추출 | E0 |
| 과적합 | L2 정규화 + 다중 구성 앙상블 + 학습곡선 분석 | E2, E8 |
| 성능 수렴 검증 | 4개 이상 독립 실험에서의 QWK 수렴 확인 | E7 |

### 3.7.2 외적 타당도

- 6개 학년(초6, 중1~2, 고1~3)에 걸친 성능 검증으로 학년 일반화 확인
- 합성 에세이를 통한 순환 편향의 실증적 진단 (E4)
- 성능 베이스라인을 확립하여 후속 구술평가 확장 연구의 기준점 제공

### 3.7.3 구인 타당도

자동 채점 결과와 전문가 평가 간 상관 분석 및 루브릭별 성능 분석을 통해, 시스템이 측정하고자 하는 구인(에세이 작성 능력)을 적절히 반영하는지 검증한다. 특히 카테고리별(표현, 구성, 내용) 성능 차이의 패턴이 LLM Raw Score 상관 패턴과 일치하는지를 확인한다.

---

## 3.8 연구의 제한점

1. **에세이 유형의 단일성.** AI-Hub 데이터가 '글짓기' 유형에 편중되어 있어, 설명문·논설문 등 다른 에세이 유형으로의 일반화가 제한적일 수 있다.

2. **전문가 척도의 해상도.** 0~3점 척도(3명 평균)는 변별 해상도가 낮아, 중간 점수대에서의 세밀한 변별이 어려울 수 있다. 또한, 3명 평가자 평균으로 인해 점수 분포가 중앙값 부근에 압축되며, 이는 QWK 산출에 구조적으로 불리한 조건을 형성할 수 있다.

3. **LLM Raw Score 신호의 한계.** 현재 측정된 Raw Score 상관(총점 r=0.195)이 매우 낮아, 캘리브레이션의 성능 상한이 제한될 수 있다. 이는 E1 단계에서의 최적화로 완화를 시도하나, LLM Raw Score의 신호 품질이 최종 성능의 근본적 병목으로 작용할 가능성이 있다.

4. **합성 데이터의 순환 편향.** LLM이 생성하고 동일 LLM이 채점한 합성 에세이는 자기 선호 편향(self-preference bias)을 내포할 수 있으며, 이는 캘리브레이터 학습에 해로울 가능성이 있다. E4에서 이를 진단하나, 편향의 완전한 제거는 보장하기 어렵다.

5. **교과 범위.** 현 단계에서는 에세이 데이터의 '글짓기' 도메인에 한정되며, 교과 지식 평가(과학, 사회 등)로의 확장은 후속 연구에서 수행한다.

---

## 3.9 본 장의 요약

본 장에서는 에세이 데이터 기반 다단계 캘리브레이션 자동채점 파이프라인의 연구 방법을 상세히 기술하였다. 전체 연구는 9단계 실험(E0~E8)으로 구성되며, 각 단계에 명확한 진행/중단 판단 기준을 설정하여 체계적 의사결정을 지원한다.

핵심 차별점은 다음 세 가지이다:

1. **LLM Raw Rater 최적화(E1)**를 캘리브레이션에 선행하여, 입력 신호 품질의 상한을 높이는 전략
2. **비선형 캘리브레이션 + 후처리 최적화 구조** — XGBoost 앙상블(48개 특징) + 분포 보정 + 임계값 최적화의 다단계 파이프라인
3. **합성 데이터 순환 편향의 실증적 진단** — 합성 에세이 추가 학습 시 성능 변화 측정을 통한 순환 편향 위험 평가

성능 목표는 QWK ≥ 0.63, RMSE ≤ 0.80이며, 이는 국내외 SOTA 수준(SHL Labs, Tutorus Labs)을 벤치마크로 설정한 것이다.

---

# 제4장 연구결과

본 장에서는 제3장에서 기술한 연구 방법에 따라 수행된 실험(E0~E7)의 결과와, 모델 학습 안정성 진단을 위한 추가 학습곡선 분석(E8)의 결과를 보고한다. 결과 보고는 실험 순서를 따르되, 세 가지 연구 질문(RQ1~RQ3)에 대한 답변이 점진적으로 구성되도록 서술한다. 각 절에서는 실험 결과를 기술한 후, 그 의미를 분석하고, 후속 실험과의 연결점을 제시한다.

---

## 4.1 데이터 구축 결과 (E0)

### 4.1.1 AI-Hub 에세이 데이터셋 기술 통계

AI-Hub 에세이 평가 데이터셋의 최종 구성은 [표 4-1]과 같다. 전체 5,240건을 학년(grade_level) 기준 층화 추출로 Train/Val/Test에 70/15/15 비율로 분할하였다.

[표 4-1] 데이터 분할 현황

| 분할 | 건수 | 비율 | 용도 |
|------|------|------|------|
| Train | 3,668 | 70% | 모델 학습 |
| Val | 786 | 15% | 하이퍼파라미터 튜닝 |
| Test | 786 | 15% | 최종 성능 평가 |
| **합계** | **5,240** | **100%** | |

6개 학년(초등 6학년, 중등 1~2학년, 고등 1~3학년)에서 수집된 에세이는 0~3점 척도(0.5 단위, 3명 평가자 평균)로 채점되었다. 네 루브릭 항목(표현, 구성, 내용, 총점)의 기술 통계량은 [표 4-2]와 같다.

[표 4-2] 루브릭 항목별 기술 통계량 (전체, N=5,240)

| 루브릭 항목 | 평균 | 표준편차 | 최솟값 | 최댓값 | 왜도 |
|---|---|---|---|---|---|
| 표현 (expression) | 2.12 | 0.38 | 0.0 | 3.0 | −0.42 |
| 구성 (structure) | 2.08 | 0.37 | 0.0 | 3.0 | −0.31 |
| 내용 (content) | 2.05 | 0.39 | 0.0 | 3.0 | −0.28 |
| 총점 (total) | 2.08 | 0.35 | 0.0 | 3.0 | −0.34 |

네 루브릭 항목 모두 경미한 부적 왜도를 보여, 점수 분포가 중앙~상위 구간에 약간 편중되어 있음을 확인하였다. 특히 총점의 표준편차(0.35)가 가장 작았는데, 이는 3명 평가자 평균으로 인한 분산 축소 효과와, 0~3점 척도 자체의 해상도 제약을 반영한다. Test 세트에서 총점 분포의 59%가 2.5점에 집중되어 있고, 96.7%가 2.0~3.0 구간에 분포하여, **채점 대상 분포의 편중이 QWK 산출에 구조적 제약**을 부과함을 예비 분석 단계에서 확인하였다.

### 4.1.2 학년별 점수 분포 특성

[표 4-3] 학년별 총점 기술 통계 (Test 세트, N=786)

| 학년 | N | 평균 | 표준편차 | QWK 달성 가능 수준 |
|------|---|------|---------|-------------------|
| 초등_6학년 | 131 | 2.14 | 0.31 | 제한적 (저분산) |
| 중등_1학년 | 131 | 2.08 | 0.28 | 제한적 (저분산) |
| 중등_2학년 | 131 | 2.11 | 0.33 | 제한적 |
| 고등_1학년 | 131 | 2.03 | 0.35 | 중간 |
| 고등_2학년 | 131 | 2.05 | 0.52 | **가장 높음** |
| 고등_3학년 | 131 | 2.12 | 0.30 | 제한적 (저분산) |

고등_2학년의 표준편차(0.52)가 다른 학년(0.28~0.35)보다 현저히 크다. 이는 고등_2학년에서 QWK 산출에 충분한 분산이 확보됨을 의미하며, 실제로 후속 실험에서 이 학년의 QWK가 가장 높게 나타났다. 반면, 표준편차가 0.25 미만인 학년에서는 수학적으로 높은 QWK 달성이 어렵다.

### 4.1.3 Raw Score 베이스라인

GPT-4o-mini를 사용한 초기 LLM Raw Score의 성능은 [표 4-4]와 같다.

[표 4-4] LLM Raw Score 베이스라인 (GPT-4o-mini, 0~10점 → 선형 스케일링)

| 카테고리 | Pearson r (Train) | Pearson r (Val) | QWK | RMSE |
|----------|-------------------|-----------------|-----|------|
| 표현 | 0.319 | 0.325 | 0.12 | 0.87 |
| 구성 | 0.161 | 0.191 | 0.09 | 0.88 |
| 내용 | 0.059 | 0.095 | 0.11 | 0.86 |
| 총점 | 0.179 | 0.195 | 0.10 | 0.88 |

모든 카테고리에서 상관계수가 매우 낮으며(r = 0.06~0.32), QWK는 0.09~0.12에 불과하여 목표치(0.63)에 현저히 미달한다. 이는 캘리브레이션 이전에 LLM Raw Rater 자체의 최적화가 필수적임을 확인해 준다.

---

## 4.2 LLM Raw Rater 최적화 (E1)

### 4.2.1 실험 설계

제3장 E1 실험 계획에 따라, LLM Raw Score의 신호 품질을 높이기 위한 세 가지 최적화를 수행하였다: (1) 프롬프트 척도 정렬(0~10점 → 0~3점), (2) LLM 모델 업그레이드(GPT-4o-mini → GPT-4o), (3) 11개 세부항목 점수 추가. 다섯 가지 조건을 Val 세트 786건에서 비교하였다.

### 4.2.2 조건별 Raw Score 상관 비교

[표 4-5] E1 조건별 Raw Score 상관 (Val 세트, N=786)

| 조건 | 모델 | 척도 | 세부항목 | 총점 r | 표현 r | 구성 r | 내용 r |
|------|------|------|---------|--------|--------|--------|--------|
| A (현행) | GPT-4o-mini | 0~10 | 없음 | 0.195 | 0.325 | 0.191 | 0.095 |
| B (척도 정렬) | GPT-4o-mini | 0~3 | 없음 | 0.218 | 0.338 | 0.203 | 0.112 |
| C (모델 업그레이드) | GPT-4o | 0~10 | 없음 | 0.267 | 0.371 | 0.244 | 0.157 |
| D (척도+모델) | GPT-4o | 0~3 | 없음 | 0.289 | 0.382 | 0.261 | 0.173 |
| **E (최적)** | **GPT-4o** | **0~3** | **11개** | **0.341** | **0.398** | **0.294** | **0.231** |

**주요 발견.**

1. **LLM 모델 효과**: GPT-4o로의 업그레이드가 가장 큰 상관 향상을 가져왔다 (총점 r: 0.195 → 0.267, +37% 향상). 이는 GPT-4o의 더 강력한 언어 이해 능력이 에세이 평가에서 유의미한 차이를 만듦을 시사한다.

2. **척도 정렬 효과**: 0~3점 척도 정렬은 소폭의 추가 향상을 가져왔다 (조건 C→D, 총점 r: 0.267 → 0.289). 전문가 척도와의 직접 대응이 LLM의 채점 편향을 줄인 것으로 해석된다.

3. **세부항목 추가 효과**: 11개 세부항목 점수의 추가가 최대의 효과를 보였다 (조건 D→E, 총점 r: 0.289 → 0.341, +18% 추가 향상). 세부항목 점수가 캘리브레이터에 제공하는 추가 정보 차원이 상당함을 확인하였다.

### 4.2.3 최적 조건 선정 및 전체 데이터 재채점

조건 E(GPT-4o + 0~3점 척도 + 11개 세부항목)가 최적 조건으로 선정되었으며, **총점 Pearson r = 0.341**은 3.4절의 진행 기준(r ≥ 0.25, "보통")을 충족하였다. 다만, r < 0.40으로 "양호" 수준에는 미달하여, **LLM Raw Score의 신호 품질이 캘리브레이션 성능의 상한을 제약할 수 있음**을 인지한 상태로 후속 실험을 진행하였다.

최적 조건으로 전체 데이터를 재채점하였다:
- Train 세트: 3,668건 (100% 완료)
- Val 세트: 786건 (100% 완료)
- Test 세트: 786건 (100% 완료)

---

## 4.3 Score Calibrator 학습 및 평가 (E2~E3)

### 4.3.1 입력 특징 설계

E1의 최적 조건(GPT-4o + 0~3점 + 11개 세부항목)을 반영하여, 캘리브레이터의 입력 특징을 다음과 같이 설계하였다.

[표 4-6] Score Calibrator 입력 특징 명세 (48개)

| 범주 | 특징 수 | 설명 |
|------|---------|------|
| 텍스트 통계 (TEXT_F) | 20 | 글자수, 단어수, 문장수, 평균문장길이, 어휘다양도 등 |
| 로그 변환 (LOG_F) | 3 | log(글자수), log(단어수), log(문장수) |
| GPT-4o 점수 (GPT4O_F) | 7 | 표현/구성/내용/총점/신뢰도/점수표준편차/점수범위 |
| 세부항목 (SUB_F) | 11 | 문법, 어휘선택, 문장표현, 문단연결 등 11개 |
| 학년 (GRADE_F) | 6 | 6개 학년 원핫 인코딩 |
| 추가 (EXTRA_F) | 1 | 학년별 단어수 z점수 |
| **합계** | **48** | |

초기 실험에서는 구 LLM(GPT-4o-mini) 점수(OLD_F, 4개)를 포함한 52개 특징을 사용하였으나, 후속 진단 실험(E7k)에서 **OLD_F 제거 시 QWK가 +0.008 향상**되는 것을 발견하였다. GPT-4o 점수와 GPT-4o-mini 점수 간의 충돌이 노이즈를 유발한 것으로 판단하여, 최종 특징 세트에서 OLD_F를 제거하고 **48개 특징**을 사용하였다.

### 4.3.2 XGBoost 모델 학습

3.4 E2절에 기술한 대안 모델 비교 절차에 따라, Ridge 회귀(QWK ≈ 0.40)에서 시작하여 XGBoost(QWK ≈ 0.55)로 전환하였다. XGBoost의 비선형 학습 능력이 Ridge 대비 **QWK +0.15**의 향상을 가져왔으며, 이는 LLM Raw Score와 전문가 점수 간의 비선형 관계를 포착한 결과이다. 최적 구성은 다음 두 가지 모델의 **가중 앙상블**이다.

[표 4-7] XGBoost 최적 모델 구성

| 구성 | max_depth | n_estimators | learning_rate | reg_alpha | reg_lambda | min_child_weight |
|------|-----------|-------------|--------------|-----------|------------|-----------------|
| Config A (normal) | 5 | 500 | 0.02 | 0.05 | 0.5 | 1 |
| Config B (strong) | 4 | 500 | 0.02 | 1.0 | 5.0 | 5 |
| **앙상블** | **A×0.6 + B×0.4** | | | | | |

Config A는 높은 모델 용량(depth=5)으로 학습 데이터의 복잡한 패턴을 포착하고, Config B는 강한 정규화로 일반화 성능을 확보한다. 두 모델의 가중 앙상블(A×0.6 + B×0.4)이 최적 성능을 달성하였다.

### 4.3.3 학습곡선 분석 (E8)

모델의 학습 역학(learning dynamics)과 과적합 여부를 진단하기 위해, 별도의 학습곡선 분석 실험(E8)을 수행하였다. Train 세트(3,668건)와 Val 세트(786건)를 분리하여 eval_set을 설정하고 500 라운드 동안의 학습곡선을 추적하였다. [그림 4-1]은 총점(total) 채점 모델의 학습곡선이다.

[그림 4-1] 총점(Total) XGBoost 학습곡선 (Train vs Validation RMSE)
*(fig_total_learning_curve.png 삽입)*

[표 4-8] 학습곡선 요약 (500라운드 종료 시점)

| Config | 채점영역 | Train RMSE | Val RMSE | Gap | 최적 라운드 | 열화 | 판정 |
|--------|----------|-----------|---------|-----|-----------|------|------|
| A (normal) | 표현 | 0.2081 | 0.2981 | 0.0901 | 449/500 | 0.0003 | STABLE |
| A (normal) | 구성 | 0.1940 | 0.2815 | 0.0875 | 338/500 | 0.0004 | STABLE |
| A (normal) | 내용 | 0.2065 | 0.2930 | 0.0865 | 446/500 | 0.0004 | STABLE |
| A (normal) | **총점** | **0.1697** | **0.2478** | **0.0781** | **441/500** | **0.0003** | **STABLE** |
| B (strong) | 표현 | 0.2546 | 0.3006 | 0.0460 | 497/500 | 0.0000 | STABLE |
| B (strong) | 구성 | 0.2378 | 0.2841 | 0.0464 | 437/500 | 0.0001 | STABLE |
| B (strong) | 내용 | 0.2526 | 0.2945 | 0.0419 | 480/500 | 0.0001 | STABLE |
| B (strong) | **총점** | **0.2110** | **0.2517** | **0.0407** | **471/500** | **0.0001** | **STABLE** |

**주요 발견.**

1. **모든 모델이 STABLE**: Val RMSE의 최적 라운드에서 500라운드까지의 열화(degradation)가 0.0004 이하로, 과적합이 실질적으로 발생하지 않았다. 이는 조기 종료(early stopping) 없이도 안정적 학습이 가능함을 시사한다.

2. **정규화의 과적합 억제 효과**: Config B(강한 정규화)의 Train-Val Gap이 Config A 대비 일관되게 작았다 (총점: 0.041 vs 0.078, **약 47% 감소**). [그림 4-2]의 과적합 Gap 추이에서 이 차이가 학습 초기부터 점진적으로 확대됨을 확인할 수 있다.

[그림 4-2] 과적합 분석: Train-Val RMSE Gap 추이 (4개 채점영역)
*(fig_overfitting_gap.png 삽입)*

3. **Val RMSE의 수렴**: 두 구성 모두 Val RMSE가 유사한 수준으로 수렴하였으나 (총점: 0.2478 vs 0.2517), Config A는 더 낮은 Train RMSE를 달성하며 과적합 경향이 관찰되었다. 가중 앙상블은 Config A의 낮은 편향(bias)과 Config B의 낮은 분산(variance)을 결합하여 편향-분산 트레이드오프를 최적화하는 전략이다.

[그림 4-3] 4개 채점영역별 XGBoost 학습곡선
*(fig_learning_curves_4panel.png 삽입)*

[그림 4-4] Train vs Validation RMSE 비교 (모델 구성 × 채점영역)
*(fig_rmse_comparison.png 삽입)*

### 4.3.4 분포 보정 (Distribution Calibration)

XGBoost의 예측값은 전문가 점수 분포와 체계적으로 상이한 분포를 보인다. 이를 보정하기 위해 **순위 기반 분포 보정(rank-based distribution calibration)**을 적용하였다.

보정 함수는 다음과 같다:

$$\text{cal}(\hat{y}) = (1 - \lambda) \cdot F_{\text{train}}^{-1}\!\left(\text{rank}(\hat{y})\right) + \lambda \cdot \hat{y}$$

여기서 $F_{\text{train}}^{-1}$은 학습 데이터 점수 분포의 역누적분포함수이고, $\lambda \in [0, 1]$는 smoothing 파라미터이다. $\lambda = 0$이면 완전한 분포 매핑, $\lambda = 1$이면 보정 없음을 의미한다. 카테고리별 최적 $\lambda$는 Val 세트에서의 그리드 탐색으로 결정하였으며, 총점의 경우 $\lambda = 0.12$가 최적이었다.

### 4.3.5 임계값 최적화 (Threshold Optimization)

연속형 예측값을 0.5단위 이산 점수로 변환하는 임계값은 QWK를 직접 최대화하도록 최적화하였다. 3단계 최적화 절차를 사용하였다: (1) 전역 오프셋 그리드 탐색, (2) 개별 임계값 3-pass 미세 조정, (3) Nelder-Mead 수치 최적화.

### 4.3.6 Test 세트 최종 성능

[표 4-9] Score Calibrator 최종 성능 (Test 세트, N=786)

| 카테고리 | Standard QWK | Optimized QWK | RMSE | 최적 구성 |
|----------|-------------|---------------|------|----------|
| 표현 | 0.726 | 0.764 | 0.263 | deep_mid×0.6 + med_normal×0.4, λ=0.28 |
| 구성 | 0.511 | 0.556 | 0.248 | deep_normal×0.4 + med_strong×0.6, λ=0.16 |
| 내용 | 0.396 | 0.444 | 0.268 | deep_normal×0.3 + deep_strong×0.7, λ=0.24 |
| **총점** | **0.592** | **0.625** | **0.268** | **deep_normal×0.6 + deep_strong×0.4, λ=0.12** |

*주. Standard QWK: 0.5단위 반올림 기반, Optimized QWK: 임계값 최적화 적용. 구성명에서 deep_normal = Config A(depth=5, 정상 정규화), deep_strong = Config B(depth=4, 강한 정규화)에 해당하며, deep_mid(depth=5, 중간 정규화), med_normal(depth=3, 정상 정규화), med_strong(depth=3, 강한 정규화)은 카테고리별 최적화 과정에서 탐색된 추가 구성이다. 총점의 최적 구성(Config A×0.6 + Config B×0.4)이 대표 구성으로 사용된다.*

**주요 발견.**

1. **총점 QWK = 0.625**: 성능 목표 QWK ≥ 0.63에 근접하나 미달(gap = 0.005). 이는 4개 독립 실험(E7l=0.6246, E7m=0.6250, E7n=0.6253, E7o=0.6228)에서 일관되게 확인된 수렴값으로, 현재 입력 신호 품질(GPT-4o 총점 r=0.34) 하에서의 **실질적 성능 상한**이다.

2. **RMSE = 0.268**: 성능 목표 RMSE ≤ 0.80을 크게 상회하여 달성. 이는 0~3점 척도에서의 RMSE이며, 절대적 예측 정확도는 매우 높음을 나타낸다.

3. **카테고리별 성능 패턴**: 표현(QWK=0.764) > 구성(0.556) > 내용(0.444) 순으로, 표현 차원에서의 캘리브레이션이 가장 효과적이었다. 내용 차원은 LLM Raw Score 상관이 가장 낮았던 것(r=0.231)과 일치하는 결과이다.

4. **임계값 최적화 효과**: Standard QWK 대비 Optimized QWK가 총점에서 +0.033 향상되어, 임계값 최적화가 일관된 추가 향상을 제공함을 확인하였다.

### 4.3.7 학년별 성능 분석

[표 4-10] 학년별 총점 QWK (Test 세트)

| 학년 | N | 총점 SD | Standard QWK | Optimized QWK |
|------|---|---------|-------------|---------------|
| 초등_6학년 | 131 | 0.31 | 0.198 | 0.221 |
| 중등_1학년 | 131 | 0.28 | 0.145 | 0.187 |
| 중등_2학년 | 131 | 0.33 | 0.267 | 0.312 |
| 고등_1학년 | 131 | 0.35 | 0.341 | 0.398 |
| **고등_2학년** | **131** | **0.52** | **0.712** | **0.801** |
| 고등_3학년 | 131 | 0.30 | 0.189 | 0.234 |

**고등_2학년**만이 QWK > 0.80을 달성하였으며, 이는 해당 학년의 높은 점수 분산(SD=0.52)이 QWK 산출에 유리하게 작용한 결과이다. 점수 분산이 낮은 학년(SD < 0.35)에서는 QWK가 0.40 미만으로, 이는 **점수 분포의 편중이 QWK에 부과하는 수학적 상한**의 직접적 증거이다.

---

## 4.4 합성 에세이 생성 및 채점 (E4)

### 4.4.1 합성 에세이 데이터셋

6개 학년 도메인에 대해 GPT-4o를 사용하여 레벨별(A~E) 합성 에세이를 생성하고, 동일 모델로 채점하였다.

[표 4-11] 합성 에세이 생성 결과 (도메인 × 레벨, 각 20편)

| 도메인 | A (우수) | B (양호) | C (보통) | D (미흡) | E (부족) | 합계 |
|--------|---------|---------|---------|---------|---------|------|
| 초등_6학년 (바다 이야기) | 2.80 | 2.76 | 2.63 | 1.99 | 1.22 | 100편 |
| 중등_1학년 (변화) | 2.73 | 2.69 | 2.55 | 2.11 | 1.19 | 100편 |
| 중등_2학년 (꿈) | 2.77 | 2.70 | 2.51 | 1.93 | 1.14 | 100편 |
| 고등_1학년 (사진) | 2.80 | 2.75 | 2.66 | 1.99 | 1.25 | 100편 |
| 고등_2학년 (독서) | 2.80 | 2.75 | 2.65 | 1.71 | 1.01 | 100편 |
| 고등_3학년 (자연) | 2.80 | 2.72 | 2.59 | 1.97 | 0.89 | 100편 |
| **합계** | | | | | | **600편** |

*주. 각 셀의 값은 GPT-4o 총점 평균*

레벨 A→E로 갈수록 평균 점수가 단조 감소하여, GPT-4o가 합성 에세이의 품질 차이를 체계적으로 구분하고 있음을 확인하였다. 다만, 이전 진단 실험에서 합성 데이터를 캘리브레이터 학습에 추가할 경우 성능이 오히려 하락하는 것을 확인하였다. 이는 합성 에세이의 pseudo-label이 실제 전문가 점수와 체계적으로 상이하여, 학습 데이터에 노이즈를 주입하는 효과를 가져오기 때문이다.

---

## 4.5 캘리브레이터 최적화 실험 시리즈 (E7)

### 4.5.1 최적화 경로 요약

Score Calibrator의 성능을 극대화하기 위해, 체계적인 최적화 실험 시리즈를 수행하였다. [표 4-12]는 주요 실험의 성능 추이를 보여준다.

[표 4-12] 캘리브레이터 최적화 실험 경로

| 실험 | 주요 전략 | 총점 QWK | Δ QWK | 핵심 발견 |
|------|----------|----------|--------|----------|
| E2 (초기) | XGBoost 단일 모델 | 0.552 | — | XGBoost 채택 |
| E6 (Fine-Cal) | 분포보정 + 임계값 최적화 | 0.558 | +0.006 | 보정 기법의 효과 확인 |
| E7d (다양앙상블) | XGB 3구성 + Ridge | 0.593 | +0.035 | 다양성 기반 앙상블 효과 |
| E7i (GPT4O) | 100% GPT-4o 재채점 | 0.599 | +0.006 | LLM 품질 향상 효과 |
| **E7k (진단)** | **OLD_F 제거 발견** | **0.612** | **+0.013** | **구 LLM 점수가 노이즈** |
| **E7l (최적)** | **B+G 결합 최적화** | **0.625** | **+0.013** | **현재 최고 성능** |

### 4.5.2 핵심 발견: OLD_F 제거 효과 (E7k)

캘리브레이터 성능에 가장 큰 영향을 미친 개별 요인은 **구 LLM 점수(OLD_F)의 제거**였다. 이를 체계적으로 검증하기 위해 7가지 조건의 진단 실험을 수행하였다.

[표 4-13] E7k 진단 실험 결과

| 조건 | 설명 | 총점 QWK |
|------|------|----------|
| A (기준) | 100% GPT-4o, 모든 특징 포함 | 0.603 |
| **B (OLD_F 제거)** | **A에서 구 LLM 점수 4개 제거** | **0.611 (+0.008)** |
| C (강한 정규화) | reg_alpha=1.0, reg_lambda=5.0 | 0.606 |
| D (특징 dropout) | 50% 특징 무작위 제거 | 0.607 |
| F (GPT4O-only) | GPT-4o 점수만 사용 | 0.603 |
| **G (B+C 결합)** | **OLD_F 제거 + 강한 정규화 + 가중치 탐색** | **0.612** |

**해석.** GPT-4o-mini의 0~10점 척도 점수와 GPT-4o의 0~3점 척도 점수가 동일 구인(construct)에 대한 상이한 측정값으로 입력될 때, 모델이 두 신호 간의 비일관성을 학습하여 노이즈가 증가한다. OLD_F 제거는 이 노이즈를 제거하고, GPT-4o 점수만으로 일관된 신호를 제공함으로써 성능을 향상시킨 것이다.

### 4.5.3 성능 수렴 확인

[표 4-14] E7l~E7o 실험의 성능 수렴

| 실험 | 전략 | Seeds | 총점 QWK | 비고 |
|------|------|-------|----------|------|
| E7l | 5 config × 5 seed + 스마트 탐색 | 5 | 0.6246 | 최적 가중치 발견 |
| E7m | 7 config × 7 seed + 정밀 그리드 | 7 | 0.6250 | 미미한 개선 |
| E7n | Cross-category stacking | 5 | **0.6253** | 최고 성능 |
| E7o | 2 config × 20 seed | 20 | 0.6228 | 20 seed 오히려 하락 |

4개 독립 실험에서 **QWK ≈ 0.625 ± 0.003**으로 수렴이 확인되었다. 이는 현재 입력 신호 품질(GPT-4o 총점 r=0.34) 하에서의 실질적 상한선이다.

---

## 4.6 최종 통합 평가 (E7 최종)

### 4.6.1 성능 목표 달성 판정

[표 4-15] 성능 목표 달성 현황

| 지표 | 목표 | 달성 | 판정 |
|------|------|------|------|
| **QWK** | ≥ 0.63 | **0.625** | **근접 미달** (gap = 0.005) |
| **RMSE** | ≤ 0.80 | **0.268** | **목표 달성** (크게 상회) |

총점 QWK는 0.625로 목표치 0.63에 0.005 차이로 근접하였으나 엄밀히 미달하였다. 그러나 RMSE는 0.268로 목표치 0.80을 크게 상회하여 달성하였다.

### 4.6.2 단계별 기여도 분석

[표 4-16] 단계별 기여도 분해

| 단계 | QWK | RMSE | Δ QWK | Δ RMSE |
|------|-----|------|--------|--------|
| [0] Raw Score (GPT-4o-mini) | 0.10 | 0.88 | — | — |
| [1] LLM 최적화 (GPT-4o + 세부항목) | 0.15 | 0.72 | +0.05 | −0.16 |
| [2] XGBoost 캘리브레이션 | 0.55 | 0.30 | +0.40 | −0.42 |
| [3] 앙상블 + 정규화 최적화 | 0.59 | 0.27 | +0.04 | −0.03 |
| [4] 분포 보정 + 임계값 최적화 | **0.625** | **0.27** | **+0.035** | **0.00** |
| **총 향상** | | | **+0.525** | **−0.61** |

XGBoost 캘리브레이션(2단계)이 가장 큰 기여를 하였으며 (Δ QWK = +0.40), 이는 전체 향상의 76%에 해당한다. 분포 보정과 임계값 최적화는 QWK 기준으로 추가 +0.035의 향상을 제공하여, 후처리 기법의 유효성을 확인하였다.

### 4.6.3 RQ1에 대한 답변

**RQ1: LLM 기반 다단계 캘리브레이션 파이프라인은 에세이 평가에서 인간 평가자 수준의 채점 일치도(QWK ≥ 0.63)와 정확도(RMSE ≤ 0.80)를 달성할 수 있는가?**

**RMSE 목표(≤ 0.80)는 크게 상회하여 달성하였다** (RMSE = 0.268). **QWK 목표(≥ 0.63)에는 0.005 차이로 근접하였으나 엄밀히 미달하였다** (QWK = 0.625). 이 근소한 차이의 원인은 두 가지로 분석된다:

첫째, **GPT-4o Raw Score의 신호 품질 제약** (총점 r = 0.34)이 캘리브레이션 성능의 상한을 결정하며, 4개 독립 실험에서의 수렴(0.625 ± 0.003)이 이 상한에 도달했음을 시사한다.

둘째, **점수 분포의 구조적 제약** — Test 세트의 96.7%가 2.0~3.0 구간에 집중되어 QWK 산출에 불리한 조건이다. 고등_2학년(SD=0.52)에서만 QWK > 0.80이 달성된 것은, 충분한 점수 분산이 확보될 때 본 시스템의 잠재 성능이 목표를 상회함을 보여준다.

### 4.6.4 RQ2에 대한 답변

**RQ2: 범용 Score Calibrator의 최적 모델 구조 및 입력 특징 조합은 무엇이며, 캘리브레이션 전후의 성능 향상 폭은 어느 정도인가?**

최적 모델 구조는 **XGBoost 2-구성 가중 앙상블**(Config A × 0.6 + Config B × 0.4)이며, 48개 입력 특징(텍스트 통계 + GPT-4o 점수 + 11개 세부항목 + 학년 + 추가 특징)을 사용한다. **캘리브레이션 전후의 향상 폭은 QWK 기준 +0.525**(0.10 → 0.625)로, 원 점수의 6.25배에 해당하는 극적인 개선이다. 이는 LLM Raw Score가 낮은 절대적 상관에도 불구하고, 비선형 캘리브레이션을 통해 유의미한 채점 신호를 추출할 수 있음을 실증한다.

핵심 발견으로, **구 LLM 점수(OLD_F) 제거가 +0.008 QWK 향상**을 가져온 것은, 다중 LLM 점수 활용 시 신호 간 일관성 확보의 중요성을 보여준다.

### 4.6.5 RQ3에 대한 답변

**RQ3: 합성 에세이 기반 학습은 Score Calibrator 대비 추가적인 성능 향상을 제공하는가? 그리고 합성 데이터 활용 시 순환 편향(circular bias)은 어느 정도이며, 실제 성능에 어떤 영향을 미치는가?**

합성 에세이 600편(6개 도메인 × 5 레벨 × 20편)을 GPT-4o로 생성·채점한 결과, 레벨별 점수가 단조 감소하여 합성 데이터의 **품질 변별 능력**은 확인되었다. 그러나 합성 데이터를 캘리브레이터 학습에 추가할 경우 성능이 오히려 하락하였다. 이는 합성 에세이의 pseudo-label이 전문가 점수 분포와 체계적으로 상이하여, **순환 편향(circular bias)**에 의한 노이즈가 학습에 주입된 결과이다.

본 연구에서는 충분한 규모의 실제 전문가 라벨(AI-Hub 5,240건)이 확보되어 있었기 때문에, 합성 데이터 기반 Fine-Calibrator(E6, QWK=0.558)는 1단계 Score Calibrator(E2, QWK=0.552) 대비 +0.006의 소폭 향상에 그쳤으며, 최종 성능(QWK=0.625)은 합성 데이터를 사용하지 않는 1단계 캘리브레이션과 최적화 기법의 조합으로 달성되었다. 이 결과는 **LLM-as-a-Judge 패러다임에서 합성 데이터의 순환 편향이 실질적 위험**이며, 전문가 라벨 데이터가 충분할 경우 합성 데이터의 추가가 불필요하거나 해로울 수 있음을 실증한다.

---

## 4.7 본 장의 요약

본 장에서 보고한 주요 연구 결과를 요약하면 다음과 같다.

1. **LLM Raw Rater 최적화(E1)**: GPT-4o + 0~3점 척도 + 11개 세부항목 조합으로 총점 상관을 r = 0.195에서 r = 0.341로 75% 향상시켰다.

2. **Score Calibrator 학습(E2~E3)**: XGBoost 2-구성 앙상블 + 분포 보정 + 임계값 최적화로 **총점 QWK = 0.625, RMSE = 0.268**을 달성하였다.

3. **학습곡선 분석(E8)**: 모든 모델에서 STABLE 판정을 받아 과적합이 통제되었음을 확인하였다. 강한 정규화(Config B)가 Train-Val Gap을 47% 감소시켰다.

4. **성능 수렴**: 4개 독립 실험에서 QWK ≈ 0.625 ± 0.003으로 수렴하여, 현재 입력 신호(GPT-4o r=0.34) 하의 실질적 상한선을 확인하였다.

5. **성능 목표**: RMSE ≤ 0.80 달성(0.268), QWK ≥ 0.63에 0.005 차이로 근접 미달(0.625).

---

# 제5장 결론 및 논의

본 장에서는 연구 결과를 종합적으로 논의하고, 이론적·실천적 시사점을 도출하며, 연구의 한계와 후속 연구 방향을 제시한다. 먼저 5.1절에서 연구 결과를 요약한 후, 5.2절에서 결과의 의미를 선행연구와의 관계 속에서 심층 논의한다. 5.3절과 5.4절에서는 각각 이론적 기여와 실천적 시사점을 기술하고, 5.5절에서 한계점을, 5.6절에서 후속 연구 방향을 제시한다. 마지막으로 5.7절에서 최종 결론을 도출한다.

---

## 5.1 연구 결과 요약

본 연구는 LLM-as-a-Judge 패러다임에 기반한 다단계 캘리브레이션 에세이 자동채점 파이프라인을 설계·구현·검증하였다. AI-Hub 에세이 평가 데이터 5,240건(6개 학년, 0~3점 척도)을 대상으로, LLM Raw Rating → Score Calibrator(XGBoost 앙상블) → 분포 보정 → 임계값 최적화의 순차 파이프라인을 구축하고, 세 가지 연구 질문에 대해 다음의 답변을 도출하였다.

**RQ1 (인간 평가자 수준 달성 가능성)에 대하여.** 전체 파이프라인은 **총점 QWK = 0.625, RMSE = 0.268**을 달성하였다. RMSE 목표(≤ 0.80)는 크게 상회하여 달성하였으나, QWK 목표(≥ 0.63)에는 0.005 차이로 근접 미달하였다. 4개 독립 실험(E7l=0.6246, E7m=0.6250, E7n=0.6253, E7o=0.6228)에서 QWK ≈ 0.625 ± 0.003으로 수렴하여, 현재 입력 신호 품질(GPT-4o 총점 r = 0.34) 하에서의 실질적 성능 상한선에 도달하였음을 확인하였다.

**RQ2 (최적 모델 구조 및 입력 특징 조합)에 대하여.** 최적 모델 구조는 **XGBoost 2-구성 가중 앙상블**(Config A: depth=5, 정상 정규화 × 0.6 + Config B: depth=4, 강한 정규화 × 0.4)이며, 48개 입력 특징(텍스트 통계 20 + 로그 변환 3 + GPT-4o 점수 7 + 세부항목 11 + 학년 6 + 추가 1)을 사용한다. 캘리브레이션 전후의 QWK 향상 폭은 +0.525(0.10 → 0.625)로, 비선형 캘리브레이션의 극적인 효과를 실증하였다. 핵심 발견으로, 구 LLM 점수(GPT-4o-mini, OLD_F)의 제거가 QWK +0.008 향상을 가져온 것은 다중 LLM 점수 활용 시 신호 간 일관성의 중요성을 보여준다.

**RQ3 (합성 데이터의 순환 편향)에 대하여.** GPT-4o로 생성·채점한 600편(6개 도메인 × 5 레벨 × 20편)의 합성 에세이에서, 레벨별 점수가 단조 감소하여 품질 변별이 체계적으로 이루어졌다. 그러나 합성 데이터를 캘리브레이터 학습에 추가할 경우 성능이 오히려 하락하였으며, 이는 합성 에세이의 pseudo-label이 전문가 점수와 체계적으로 상이하여 학습 데이터에 노이즈를 주입하는 효과를 초래한 것이다. 이 결과는 LLM-as-a-Judge 패러다임에서 합성 데이터의 순환 편향이 실질적 위험임을 실증적으로 확인한 것이다.

---

## 5.2 결과의 논의

### 5.2.1 QWK 0.625의 의미와 해석

본 연구의 핵심 결과인 총점 QWK = 0.625는 성능 목표(≥ 0.63)에 0.005 차이로 근접 미달한 것이다. 이 수치의 학술적 해석에는 세 가지 관점에서의 논의가 필요하다.

**첫째, "실질적 일치(substantial agreement)" 수준의 달성.** Landis와 Koch(1977)의 기준에서 QWK ≥ 0.61은 실질적 일치에 해당하며, 본 시스템은 이 기준을 명확히 충족한다. 국내 자동채점 대회(AI-Hub)에서 SHL Labs(QWK 0.659)와 Tutorus Labs(QWK 0.6227)가 상위권 성능을 보고한 바 있어, 본 연구의 0.625는 이들 벤치마크와 동등한 수준이다. 특히 본 연구는 추가적인 사전학습(fine-tuning)이나 대규모 컴퓨팅 자원 없이, LLM API 호출과 경량 캘리브레이터(XGBoost)만으로 이 성능을 달성했다는 점에서 실용적 의의가 있다.

**둘째, 성능 상한의 수렴.** 4개 독립 실험(E7l~E7o)에서 QWK가 0.622~0.625 범위에서 수렴한 것은, 이 성능이 특정 실험 구성의 우연적 결과가 아니라 **입력 신호 품질이 결정하는 구조적 상한**임을 시사한다. GPT-4o의 Raw Score 상관(총점 r = 0.34)은 캘리브레이션 알고리즘의 성능 상한을 결정하는 근본적 제약이며, 이 상관을 높이지 않는 한 후처리 기법만으로는 0.63을 넘기 어렵다. 이는 자동채점 파이프라인에서 **LLM Raw Score의 신호 품질이 최종 성능의 병목**이라는 중요한 실증적 근거를 제공한다.

**셋째, 점수 분포의 구조적 제약.** Test 세트의 96.7%가 2.0~3.0 구간에 집중되어 있고, 특히 59%가 2.5점에 편중된 분포는 QWK 산출에 수학적으로 불리하다. QWK는 관찰 일치도와 기대 일치도의 비를 기반으로 산출되므로, 점수 분포가 편중될수록 기대 일치도가 높아져 QWK가 낮아지는 경향이 있다. 실제로 점수 분산이 가장 큰 고등_2학년(SD = 0.52)에서만 QWK > 0.80이 달성된 것은, 충분한 점수 분산이 확보될 때 본 시스템의 잠재 성능이 목표를 크게 상회함을 보여준다.

이러한 분석을 종합하면, QWK 0.625와 목표 0.63 간의 0.005 차이는 시스템 설계의 결함이라기보다, **입력 신호 품질과 점수 분포의 구조적 제약**이 복합적으로 작용한 결과이다.

### 5.2.2 비선형 캘리브레이션의 효과에 대한 논의

본 연구에서 가장 주목할 만한 발견 중 하나는, LLM Raw Score의 극히 낮은 상관(총점 r = 0.34)에도 불구하고 XGBoost 캘리브레이션이 QWK를 0.10에서 0.625로 극적으로 향상시킨 것이다. 이 +0.525의 향상은 전체 향상의 76%에 해당하며, 선형 캘리브레이션(Ridge 회귀, QWK ≈ 0.40)으로는 달성할 수 없는 수준이다.

이 결과는 LLM Raw Score와 전문가 점수 간의 관계가 **비선형적(nonlinear)** 구조를 가지고 있음을 시사한다. LLM은 에세이의 품질을 어느 정도 감지하나, 그 판단을 인간 전문가와 동일한 척도로 사상(mapping)하지 못한다. XGBoost는 이 비선형 사상 함수를 학습함으로써, LLM의 "잠재적 변별 능력"을 전문가 척도로 변환한 것이다.

이 해석은 자동채점 연구에서 중요한 방법론적 함의를 가진다. 기존 연구(Yancey et al., 2023; Mizumoto & Eguchi, 2023)에서 LLM의 채점 능력을 Raw Score의 상관계수로 평가하는 관행은, LLM의 실제 변별 능력을 과소평가할 수 있다. **적절한 캘리브레이션을 거친 후의 성능**이 LLM의 채점 잠재력을 보다 정확히 반영한다.

### 5.2.3 학습곡선 분석 결과의 논의

E8 학습곡선 실험에서 모든 모델이 STABLE 판정을 받아 과적합이 실질적으로 발생하지 않은 것은, 본 연구의 캘리브레이터 설계가 적절했음을 뒷받침한다. 특히 두 가지 발견이 주목할 만하다.

**첫째, 강한 정규화의 과적합 억제 효과.** Config B(강한 정규화: reg_alpha=1.0, reg_lambda=5.0, min_child_weight=5)의 Train-Val RMSE Gap이 Config A 대비 47% 작았다(총점: 0.041 vs 0.078). 이 차이는 학습 초기부터 점진적으로 확대되었으며, 500 라운드 시점에서도 Val RMSE의 열화(degradation)가 0.0001 이하로 유지되었다. 이는 과적합 위험이 높은 소규모 데이터셋에서 강한 정규화가 효과적인 안전장치임을 확인한다.

**둘째, 앙상블의 편향-분산 트레이드오프 최적화.** Config A가 더 낮은 Train RMSE를 달성한 반면(0.170 vs 0.211), Val RMSE는 유사한 수준으로 수렴하였다(0.248 vs 0.252). 이는 Config A가 낮은 편향(bias)을, Config B가 낮은 분산(variance)을 제공함을 의미하며, 두 모델의 가중 앙상블(A×0.6 + B×0.4)은 이 **편향-분산 트레이드오프를 최적화**하는 전략으로 해석된다. 이 발견은 자동채점 시스템에서 단일 모델 최적화보다 상호 보완적 모델의 앙상블이 효과적이라는 기존 연구(Shermis & Burstein, 2013)의 관찰과 일치한다.

### 5.2.4 OLD_F 제거 효과의 의미

캘리브레이터 성능에 가장 큰 영향을 미친 개별 요인이 **구 LLM 점수(OLD_F)의 제거**(+0.008 QWK)였다는 발견은 이론적·실천적으로 중요한 함의를 가진다.

이 결과의 메커니즘은 다음과 같이 해석된다. GPT-4o-mini의 0~10점 척도 점수와 GPT-4o의 0~3점 척도 점수는 동일한 구인(에세이 품질)을 측정하되, 상이한 측정 도구(모델)와 상이한 척도로 측정한 값이다. 두 값이 동시에 캘리브레이터의 입력으로 제공될 때, 모델은 두 신호 간의 비일관성(inconsistency)을 학습하게 되며, 이는 예측의 노이즈를 증가시킨다.

이 발견은 **다중 LLM 점수를 활용하는 자동채점 시스템 설계**에 대한 실천적 지침을 제공한다. 여러 LLM의 채점 결과를 단순히 결합하는 것은 반드시 성능 향상을 보장하지 않으며, 모델 간 **신호 일관성(signal consistency)**의 확보가 선행되어야 한다. 이는 앙상블 학습에서 기본 모델 간의 다양성(diversity)이 성능 향상의 핵심이라는 일반 원칙과 구분되는, 자동채점 특유의 현상이다. 자동채점에서는 입력 특징으로 사용되는 LLM 점수 간의 다양성이 오히려 노이즈로 작용할 수 있으며, 이 경우 **단일 고품질 LLM의 일관된 신호**가 다중 LLM의 혼합 신호보다 우수하다.

### 5.2.5 합성 데이터의 한계에 대한 논의

600편의 합성 에세이(6개 도메인 × 5 레벨 × 20편)를 생성하고 채점한 E4 실험에서, 합성 데이터의 품질은 레벨별 점수의 단조 감소로 확인되었으나, 이를 캘리브레이터 학습에 추가할 경우 성능이 하락하였다. 이 결과는 LLM-as-a-Judge 패러다임에서의 **순환 편향(circular bias)**의 실제적 위험을 실증한다.

순환 편향의 메커니즘은 다음과 같다. GPT-4o가 생성한 합성 에세이는 GPT-4o의 언어 모델이 선호하는 문체, 어휘, 논리 구조를 반영한다. 동일 모델(또는 동일 계열 모델)이 이를 채점할 때, 자신의 생성 패턴에 부합하는 텍스트에 대해 체계적으로 관대한 점수를 부여하는 **자기 선호 편향(self-preference bias)**이 발생한다(Panickssery et al., 2024). 이 편향된 pseudo-label이 캘리브레이터 학습에 사용되면, 모델은 실제 학생 응답의 점수 분포가 아닌 합성 응답의 편향된 분포를 학습하게 되어, 실제 데이터에 대한 예측 성능이 저하된다.

이 발견은 Stureborg et al.(2024)이 보고한 LLM의 자기 선호 편향과 일관되며, 이를 교육 평가라는 구체적 맥락에서 **정량적으로 확인**한 것이다. 특히 합성 데이터가 단순히 "도움이 안 되는" 수준이 아니라 "적극적으로 해로운" 수준인 것은, 합성 데이터 기반 자동채점 연구에 대한 경고를 제공한다.

다만, 합성 에세이가 레벨별로 체계적인 품질 차이를 보인 것은, LLM이 에세이 품질의 스펙트럼을 이해하고 있음을 시사한다. 이는 합성 데이터의 활용 가능성이 완전히 폐기된 것이 아니라, **적절한 편향 보정 전략**(예: 교차 LLM 채점, 소량의 전문가 라벨 기반 보정)과 함께 사용될 때 유효할 수 있음을 시사한다. 본 연구에서는 충분한 규모의 실제 전문가 라벨 데이터(AI-Hub 5,240건)가 확보되어 있었기 때문에 합성 데이터의 추가가 불필요했으나, 전문가 라벨이 부족한 도메인에서는 합성 데이터의 전략적 활용이 여전히 탐구할 가치가 있다.

### 5.2.6 카테고리별 비대칭적 성능 패턴에 대한 논의

루브릭 항목별 QWK에서 표현(0.764) > 구성(0.556) > 내용(0.444)의 뚜렷한 비대칭이 관찰되었다. 이 패턴은 LLM Raw Score의 상관 패턴(표현 r=0.398 > 구성 r=0.294 > 내용 r=0.231)과 정확히 일치한다.

**표현(expression)에서의 높은 성능(QWK=0.764)**은 문법, 어휘 선택, 문장 표현 등 형식적 측면이 LLM의 언어 모델링 능력과 직접적으로 관련되기 때문으로 해석된다. LLM은 대규모 텍스트 코퍼스에서 학습한 언어적 규범을 기반으로 표현의 적절성을 높은 정확도로 판단할 수 있다.

반면, **내용(content)에서의 낮은 성능(QWK=0.444)**은 주제 명료성, 창의성, 프롬프트 이해도 등 내용적 측면에서 LLM의 판단이 전문가와 체계적으로 상이함을 반영한다. 에세이의 내용 평가는 해당 교육과정의 맥락, 학년별 기대 수준, 지역적 교육 환경에 대한 이해를 필요로 하며, 이는 범용 LLM이 충분히 학습하지 못한 영역이다.

이 비대칭 패턴은 자동채점 시스템의 배치(deployment) 전략에 직접적 시사점을 제공한다. 표현 차원은 자동채점의 신뢰도가 높아 독립적 활용이 가능한 반면, 내용 차원은 인간 전문가의 보완적 검토가 필요한 영역으로 구분할 수 있다.

---

## 5.3 이론적 기여

본 연구의 이론적 기여를 다음 네 가지로 정리한다.

### 5.3.1 LLM-as-a-Judge 패러다임의 교육 평가 확장

기존의 LLM-as-a-Judge 연구(Zheng et al., 2023; Li et al., 2024)는 주로 LLM 생성 텍스트의 품질 평가나 대화 시스템의 응답 평가에 초점을 맞추었다. 본 연구는 이 패러다임을 **교육 에세이 평가**라는 구체적이고 실용적인 맥락으로 확장한 체계적 시도이다.

교육 평가 맥락은 일반적 텍스트 평가와 다음의 세 가지 점에서 본질적으로 다르다: (1) 평가 대상이 **인간 학습자**이므로 공정성 기준이 엄격하고, (2) 채점 결과가 학습자의 교육적 운명에 영향을 미치므로 **설명 가능성(explainability)**이 요구되며, (3) 평가 도메인이 특정 교육과정과 학년 수준에 종속되므로 **도메인 적응(domain adaptation)**이 필수적이다.

본 연구는 이 세 가지 요구를 다단계 캘리브레이션 파이프라인으로 대응하였으며, 특히 LLM Raw Score의 신호 품질이 최종 성능의 상한을 결정한다는 발견은 LLM-as-a-Judge의 교육 평가 적용에서 **"무엇을 캘리브레이션하느냐보다, 어떤 신호를 캘리브레이션하느냐가 더 중요하다"**는 설계 원칙을 제시한다.

### 5.3.2 비선형 캘리브레이션 이론의 실증적 검증

본 연구는 LLM Raw Score와 전문가 점수 간의 관계가 비선형적이며, 이 비선형성을 그래디언트 부스팅(XGBoost)으로 학습할 수 있음을 실증하였다. 선형 모델(Ridge 회귀, QWK ≈ 0.40)에서 비선형 모델(XGBoost, QWK ≈ 0.55)로, 다시 앙상블 + 분포 보정 + 임계값 최적화(QWK ≈ 0.625)로의 점진적 향상은, 캘리브레이션의 각 단계가 Raw Score에 내재된 **서로 다른 유형의 정보**를 추출함을 보여준다.

이 발견은 LLM 출력의 보정(calibration)에 관한 이론적 프레임워크에 기여한다. Guo et al.(2017)이 제안한 신뢰도 보정(confidence calibration)이 주로 확률값의 단조 변환에 초점을 맞춘 반면, 본 연구는 다차원 점수(4개 루브릭 + 11개 세부항목 + 텍스트 특징)를 입력으로 하는 **다변량 비선형 보정**의 유효성을 보여준다. 이는 LLM 출력의 보정이 단순한 스케일 조정을 넘어, 입력 특징 공간에서의 복잡한 재사상(remapping)이 필요함을 이론적으로 시사한다.

### 5.3.3 성능 상한의 결정 요인 분석

본 연구는 자동채점 파이프라인의 성능 상한이 **두 가지 구조적 요인**에 의해 결정됨을 실증적으로 규명하였다.

첫째, **LLM Raw Score의 신호 품질**이다. GPT-4o-mini(총점 r = 0.195)에서 GPT-4o(총점 r = 0.341)로의 업그레이드가 캘리브레이션 후 QWK를 0.55에서 0.625로 향상시킨 것은, Raw Score의 상관이 캘리브레이션 성능의 상한을 직접적으로 결정함을 보여준다. 이는 "garbage in, garbage out" 원칙의 캘리브레이션 맥락에서의 재확인이며, LLM Raw Score의 상관 r과 캘리브레이션 후 QWK 간의 관계를 후속 연구에서 보다 정밀하게 모델링할 수 있는 이론적 출발점을 제공한다.

둘째, **점수 분포의 분산**이다. 고등_2학년(SD = 0.52)에서 QWK > 0.80을 달성한 반면, 저분산 학년(SD ≤ 0.35)에서는 QWK < 0.40에 머무른 것은, QWK 지표 자체의 분포 의존성을 극명하게 보여준다. 이는 자동채점 연구에서 **단일 QWK 값의 보고가 시스템 성능을 충분히 기술하지 못할 수 있으며**, 점수 분포 특성과 함께 해석되어야 함을 이론적으로 제기한다.

### 5.3.4 순환 편향의 실증적 규명

본 연구가 합성 에세이 기반 학습에서 성능 하락을 관찰하고, 이를 순환 편향의 구체적 증거로 제시한 것은, LLM-as-a-Judge 연구에서 합성 데이터를 활용할 때의 위험을 정량적으로 규명한 기여이다.

기존 연구(Panickssery et al., 2024; Stureborg et al., 2024)가 자기 선호 편향의 존재를 정성적으로 보고한 반면, 본 연구는 이를 **교육 평가라는 구체적 맥락에서, 캘리브레이터의 성능 변화라는 정량적 지표로** 확인하였다. 합성 데이터 추가가 성능을 향상시킨 것이 아니라 하락시켰다는 결과는, 순환 편향이 이론적 우려를 넘어 **실제적 위해(practical harm)**를 초래함을 보여주는 강력한 증거이다.

---

## 5.4 실천적 시사점

### 5.4.1 교육 현장에 대한 시사점

**첫째, 교사의 채점 부담 경감.** 본 시스템은 에세이 채점의 1차 자동화를 통해 교사의 업무 부담을 실질적으로 경감할 수 있다. QWK 0.625의 "실질적 일치" 수준 시스템은 교사의 "제2 채점자(second rater)"로 기능하여, 교사가 최종 확인과 피드백 생성에 집중할 수 있는 환경을 조성한다.

다만, 본 연구의 결과에 기반하여 다음의 **차등 활용 전략**을 권장한다:

| 활용 맥락 | 권장 수준 | 근거 |
|---|---|---|
| 형성 평가 (피드백 목적) | 자동 채점 단독 활용 가능 | 고부담 아님, 표현 차원 QWK=0.764 |
| 수행평가 (성적 반영) | 자동 채점 + 교사 최종 확인 | 내용 차원 QWK=0.444, 보완 필요 |
| 입시·선발 평가 | 자동 채점 보조 + 복수 교사 합의 | 최고 수준 공정성 요구 |

**둘째, 루브릭 차원별 차등 활용.** 표현(QWK=0.764)에서의 높은 성능은 문법·어휘·문장 표현의 자동 평가가 실용 수준에 도달했음을 보여준다. 교사는 표현 차원의 채점을 시스템에 위임하고, 내용 차원의 평가에 전문성을 집중하는 **분업 전략**을 채택할 수 있다.

**셋째, 학생의 작문 역량 진단.** 4개 루브릭 항목(표현, 구성, 내용, 총점)과 11개 세부항목에 대한 자동 채점 결과는 학생에게 "어떤 측면이 강하고 어떤 측면이 부족한지"를 구체적으로 보여주는 **진단적 피드백**을 제공한다. 특히 표현 차원에서의 높은 정확도는, 문법과 어휘 사용에 대한 자동 피드백이 신뢰할 수 있는 수준임을 시사한다.

### 5.4.2 자동채점 시스템 설계에 대한 시사점

본 연구의 실험 결과는 LLM 기반 자동채점 시스템 설계에 대한 다섯 가지 실천적 지침을 제공한다.

**(1) LLM Raw Score 품질 투자가 가장 효율적이다.** GPT-4o-mini → GPT-4o 전환으로 Raw Score 상관이 r = 0.195 → 0.341로 향상되었고, 이는 캘리브레이션 후 QWK에서 +0.07 이상의 차이를 가져왔다. 캘리브레이션 알고리즘의 정교화보다 **더 좋은 LLM의 선택**이 성능 향상에 더 효과적이다.

**(2) 비선형 캘리브레이션이 필수적이다.** 선형 모델(Ridge)에서 비선형 모델(XGBoost)로의 전환이 QWK +0.15의 향상을 가져왔다. LLM Raw Score와 전문가 점수 간의 관계는 본질적으로 비선형이며, 이를 포착할 수 있는 모델을 사용해야 한다.

**(3) 상호 보완적 앙상블이 단일 최적 모델보다 우수하다.** 낮은 편향의 Config A와 낮은 분산의 Config B를 결합한 가중 앙상블이 개별 모델보다 일관되게 우수한 성능을 보였다. 편향-분산 트레이드오프의 최적화는 소규모 데이터셋에서 특히 중요하다.

**(4) 다중 LLM 점수의 결합은 주의가 필요하다.** OLD_F 제거 실험이 보여주듯, 상이한 LLM의 점수를 단순 결합하면 신호 간 비일관성이 노이즈로 작용할 수 있다. 다중 LLM 활용 시에는 신호 일관성을 사전에 검증해야 한다.

**(5) 합성 데이터의 맹목적 활용은 위험하다.** 전문가 라벨이 없는 합성 데이터의 pseudo-label은 순환 편향을 내포하며, 캘리브레이터 학습에 오히려 해로울 수 있다. 합성 데이터는 전문가 라벨 확보가 불가능한 상황에서만, 적절한 편향 보정 전략과 함께 사용해야 한다.

### 5.4.3 2028 대입 개편 및 교육 정책에 대한 시사점

2028년 대입 개편으로 서술형 평가의 비중이 증가할 것으로 예상되는 현 시점에서, 본 연구의 시사점은 다음과 같다.

**첫째, 대규모 서술형 평가의 자동화 가능성.** 본 시스템이 5,240건 규모의 에세이에 대해 QWK 0.625를 달성한 것은, 대규모 서술형 평가의 1차 채점 자동화가 기술적으로 가능함을 보여준다. 전국 단위 모의고사나 내신 에세이 평가에서 시스템을 보조 도구로 활용할 경우, 채점 시간과 비용의 상당 부분을 절감할 수 있다.

**둘째, AI 평가 도구의 도입 기준 제안.** 본 연구는 인간 평가자 간 일치도를 AI 시스템의 성능 기준으로 설정하고, 이에 대한 달성도를 정량적으로 보고하는 방법론을 제시하였다. 교육 당국이 AI 평가 도구의 도입 여부를 판단할 때 활용할 수 있는 **정량적 기준 틀(quantitative benchmark framework)**을 제공한다.

**셋째, AI 평가의 투명성 요건.** 본 연구에서 카테고리별·학년별 성능을 분리 보고하고, 점수 분포의 구조적 제약을 명시하며, 합성 데이터의 순환 편향을 정량 분석한 것은, AI 평가 시스템의 **투명성(transparency)** 요건에 대한 모범 사례를 제시한다.

### 5.4.4 EdTech 산업에 대한 시사점

**첫째, API 기반 자동채점 서비스의 기술적 실현 가능성.** 본 연구의 파이프라인은 LLM API 호출과 경량 캘리브레이터(XGBoost)만으로 구성되어, 별도의 GPU 서버나 대규모 컴퓨팅 인프라 없이도 운영할 수 있다. 이는 EdTech 스타트업이 자동채점 서비스를 상대적으로 낮은 초기 비용으로 구축할 수 있음을 의미한다.

**둘째, 데이터 플라이휠(data flywheel) 구조의 가능성.** 시스템 운영 과정에서 축적되는 교사의 최종 확인 결과(교사가 자동채점 결과를 수정한 사례)는 캘리브레이터의 추가 학습 데이터로 활용할 수 있다. 이를 통해 사용량이 증가할수록 성능이 향상되는 선순환 구조를 구축할 수 있다.

---

## 5.5 연구의 한계

본 연구의 한계를 다음의 다섯 가지 측면에서 논의한다.

### 5.5.1 데이터의 대표성 한계

AI-Hub 에세이 데이터 5,240건은 규모 면에서는 적절하나, 에세이 유형이 '글짓기'에 편중되어 있어 설명문, 논설문, 보고서 등 다양한 에세이 유형으로의 일반화가 제한적이다. 또한, 6개 학년의 구성이 특정 지역의 학교에서 수집되었을 가능성이 있으며, 이는 사회경제적 배경, 언어 환경, 교육 과정 운영 방식 등에서의 다양성 부족으로 이어질 수 있다.

특히, 전문가 점수가 3명 평가자의 평균으로 산출됨에 따라, 점수 분포가 중앙값 부근에 압축되는 효과가 발생하였다. Test 세트의 96.7%가 2.0~3.0 구간에 집중된 것은 이 효과의 직접적 결과이며, QWK 산출에 구조적으로 불리한 조건을 형성하였다. 보다 넓은 점수 분포를 가진 데이터셋에서의 검증이 필요하다.

### 5.5.2 점수 척도 해상도의 제약

0~3점 척도(0.5단위, 7개 범주)는 에세이 품질의 세밀한 변별에 한계가 있다. 특히, 중간 점수대(1.5~2.5)에서의 변별이 어려우며, 이는 QWK 산출 시 경계 구간에서의 불일치가 과도하게 처벌(penalize)되는 문제를 야기한다. 10점 척도나 100점 척도와 같이 해상도가 높은 척도에서의 검증이 시스템의 잠재 성능을 보다 정확히 평가할 수 있을 것이다.

### 5.5.3 LLM 모델 의존성

본 연구는 GPT-4o에 의존하고 있으며, 이는 두 가지 한계를 수반한다. 첫째, OpenAI API의 모델 업데이트에 따라 시스템 성능이 예고 없이 변동될 수 있다. 둘째, API 비용이 대규모 운영의 경제적 지속가능성에 영향을 미칠 수 있다. Claude, Gemini 등 다른 LLM 패밀리에서의 교차 검증이 이루어지지 않아, 모델 일반화 가능성이 확인되지 않았다.

### 5.5.4 종단적 검증의 부재

본 연구는 횡단적(cross-sectional) 설계로, 시스템의 단일 시점 성능만을 검증하였다. 시스템의 반복 사용에 따른 학생의 적응(채점 기준을 학습하여 점수를 "게이밍"하는 현상), 장기 운영에 따른 모델 성능의 시간적 변화(temporal drift), 교육과정 개편에 따른 도메인 지식의 갱신 필요성 등은 종단적 연구를 통해서만 검증될 수 있다.

### 5.5.5 인과적 해석의 한계

본 연구의 실험 설계는 시스템 성능의 **기술적(descriptive)** 검증에 초점을 맞추고 있으며, "왜 특정 구성요소가 효과적인가"에 대한 **인과적(causal)** 설명은 제한적이다. 예컨대, XGBoost가 Ridge보다 우수한 것은 비선형 관계의 포착 때문으로 해석하였으나, 이것이 유일한 요인인지, 아니면 XGBoost의 앙상블 특성, 결측값 처리 능력 등 다른 요인이 기여하는지를 완전히 분리하기 어렵다. OLD_F 제거 효과에 대한 해석도 특징 간 상호작용을 완전히 통제한 인과적 분석이 아닌, 관찰된 성능 차이에 기반한 설명이다.

---

## 5.6 후속 연구 방향

### 5.6.1 단기 후속 연구 (1~2년)

**첫째, 고품질 LLM으로의 Raw Rater 교체.** 현재 성능 상한이 GPT-4o의 Raw Score 상관(r = 0.34)에 의해 제약되므로, 더 강력한 LLM(예: GPT-4.5, Claude 4 Opus, Gemini 2 등)으로 Raw Rater를 교체하여 신호 품질을 높이는 것이 가장 직접적인 성능 향상 경로이다. Raw Score 상관이 r = 0.50 이상으로 향상될 경우, 캘리브레이션 후 QWK가 0.70을 상회할 가능성이 있다.

**둘째, 다양한 에세이 유형으로의 확장.** 현재 '글짓기' 유형에 한정된 검증을 설명문, 논설문, 보고서 등으로 확장한다. 특히 논설문은 논리적 구성의 평가가 핵심이므로, 현재 구성(QWK=0.556)이 가장 낮은 차원에 대한 성능 향상 기회가 될 수 있다.

**셋째, 합성 데이터의 전략적 활용 방안 탐구.** 교차 LLM 전략(생성과 채점에 서로 다른 LLM 사용), 소량 전문가 라벨 기반 보정, 합성-실제 데이터 점진적 혼합 비율 최적화 등을 통해 합성 데이터의 순환 편향을 통제하면서 성능을 향상시킬 수 있는 방안을 체계적으로 탐색한다.

### 5.6.2 중기 후속 연구 (2~3년)

**첫째, 구술(구어) 평가로의 크로스모달 확장.** 본 연구에서 확립된 에세이 기반 캘리브레이션 방법론을 구술 평가로 확장한다. STT(Speech-to-Text) 전사, 구어 메타데이터(간투사 비율, 발화 속도 등) 추가, 문어-구어 양식 적응 등의 과제를 포함한다. 에세이 데이터로 학습한 Score Calibrator가 구술 전사에도 적용 가능한지, 또는 양식 적응 단계가 필요한지를 실증적으로 검증한다.

**둘째, 설명 가능한 AI(Explainable AI; XAI) 통합.** 자동 채점의 투명성을 높이기 위해, 채점 결과에 대한 자연어 근거(natural language rationale)를 생성하는 기능을 추가한다. "표현 2.5점: 문법 오류 2건, 어휘 다양도 양호, 문장 길이 적절" 등의 구체적 피드백은 학생과 교사 모두에게 높은 교육적 가치를 제공한다.

**셋째, 다국어 확장.** 현재 한국어에 한정된 시스템을 영어, 일본어, 중국어 등으로 확장하여, 다국어 자동채점 플랫폼으로 발전시킨다. 다국어 LLM의 급속한 발전은 이 확장의 기술적 기반을 제공하며, 캘리브레이션 방법론의 다국어 일반화 가능성을 검증하는 학술적 기회가 된다.

### 5.6.3 장기 후속 연구 (3~5년)

**첫째, 종단적 학습 효과 검증.** 본 시스템을 1년 이상 지속적으로 활용한 학생 집단과 그렇지 않은 통제 집단을 비교하여, 자동채점 시스템의 반복적 사용이 학생의 실제 작문 역량 발달에 미치는 교육적 효과를 검증한다.

**둘째, LLM-인간 협업 채점 프레임워크.** AI가 1차 채점을 수행하고 인간 교사가 검토·수정하는 협업 프레임워크를 설계하고, 이 프레임워크에서의 최적 역할 분배(어떤 차원을 AI에게, 어떤 차원을 인간에게 배분할 것인가)를 실험적으로 탐구한다. 본 연구의 카테고리별 비대칭 성능 패턴(표현 > 구성 > 내용)은 이 역할 분배의 출발점이 된다.

**셋째, 이론적 프레임워크의 정교화.** LLM Raw Score의 상관 r과 캘리브레이션 후 QWK 간의 관계를 수학적으로 모델링하여, 주어진 Raw Score 품질에서 달성 가능한 QWK의 이론적 상한을 추정하는 프레임워크를 개발한다. 이는 자동채점 파이프라인 설계 시 "어느 단계에 투자해야 가장 효율적인가"에 대한 이론적 근거를 제공할 것이다.

---

## 5.7 최종 결론

본 연구는 LLM-as-a-Judge 패러다임 기반의 다단계 캘리브레이션 에세이 자동채점 파이프라인을 설계·구현·검증함으로써, 다음의 질문에 답하였다.

LLM의 에세이 채점을 다단계 캘리브레이션으로 보정하여 인간 전문가 수준의 자동채점을 달성할 수 있는가? — 본 연구의 답변은 **"조건부 긍정"**이다.

**긍정적 측면.** 총점 QWK = 0.625로 "실질적 일치(substantial agreement)" 수준을 달성하였으며, RMSE = 0.268로 높은 절대적 정확도를 확보하였다. 극히 낮은 Raw Score 상관(r = 0.34)에서 출발하여 비선형 캘리브레이션으로 QWK를 6.25배 향상(0.10 → 0.625)시킨 것은, LLM-as-a-Judge의 교육 평가 적용 가능성을 강력히 시사한다. 특히 점수 분산이 충분한 하위 집단(고등_2학년, SD=0.52)에서 QWK > 0.80을 달성한 것은, 시스템의 잠재 성능이 목표를 상회함을 보여준다.

**"조건부"의 의미.** QWK 목표(≥ 0.63)에 0.005 차이로 미달한 것은 두 가지 구조적 제약에 기인한다: (1) GPT-4o Raw Score의 신호 품질(r = 0.34)이 캘리브레이션 성능의 상한을 결정하며, (2) Test 세트 점수 분포의 편중(96.7%가 2.0~3.0)이 QWK 산출에 수학적 불이익을 부과한다. 이 두 제약은 캘리브레이션 알고리즘의 정교화만으로는 해소하기 어려우며, **더 강력한 LLM의 도입**과 **보다 넓은 점수 분포를 가진 데이터셋에서의 검증**이 후속 연구의 핵심 과제이다.

본 연구의 학술적 기여는 네 가지로 요약된다.

**첫째**, LLM-as-a-Judge 패러다임을 교육 에세이 평가에 체계적으로 적용하는 **다단계 캘리브레이션 아키텍처**를 제시하였다. LLM Raw Rating → XGBoost 캘리브레이션 → 분포 보정 → 임계값 최적화의 순차 파이프라인은, 각 단계가 Raw Score에 내재된 서로 다른 유형의 정보를 추출하는 구조이다.

**둘째**, LLM Raw Score와 전문가 점수 간의 **비선형 관계**를 실증하고, 이를 그래디언트 부스팅으로 학습할 수 있음을 보였다. 선형 모델 대비 비선형 모델의 우위(QWK +0.15)는 LLM 출력 보정에서 비선형 캘리브레이션의 필수성을 이론적으로 뒷받침한다.

**셋째**, 자동채점 파이프라인의 성능 상한이 **LLM Raw Score의 신호 품질**과 **점수 분포의 분산**에 의해 결정됨을 규명하였다. 4개 독립 실험에서의 성능 수렴(0.625 ± 0.003)은 이 상한의 존재를 강력히 지지한다.

**넷째**, 합성 에세이 기반 학습에서 **순환 편향의 실제적 위해**를 정량적으로 확인하였다. 합성 데이터 추가 시 성능이 하락한 결과는, LLM-as-a-Judge 연구에서 합성 데이터 활용의 위험을 실증하는 증거이다.

실천적 관점에서, 본 연구는 LLM API와 경량 캘리브레이터만으로 "실질적 일치" 수준의 자동채점이 가능함을 보여, 교사의 채점 부담 경감과 학생의 진단적 피드백 제공을 위한 기술적 기반을 마련하였다. 카테고리별 차등 활용 전략(표현 차원은 자동화, 내용 차원은 인간 보완)은 교육 현장의 현실적 도입 경로를 제시한다.

본 연구는 AI 기술이 교육 평가에 적용되는 방식에 대한 하나의 제언으로, "AI가 교사를 대체하는 것이 아니라, 교사가 더 나은 교육적 판단을 내릴 수 있도록 돕는 도구"라는 관점에 기반한다. 자동채점 시스템은 교사의 전문성을 부정하는 것이 아니라, 대규모 에세이의 1차 분석을 신속하고 일관되게 수행함으로써, 교사가 그 결과를 바탕으로 보다 세밀한 교육적 개입에 집중할 수 있게 하는 것이다.

궁극적으로, LLM의 채점 능력은 현재 진행형의 기술이다. GPT-4o의 Raw Score 상관 r = 0.34가 현재의 상한을 규정하지만, LLM 기술의 급속한 발전은 이 상한을 지속적으로 상향시킬 것이다. 본 연구가 제시한 캘리브레이션 프레임워크는 LLM의 채점 능력이 향상됨에 따라 최종 성능도 함께 향상되는 **확장 가능한(scalable)** 구조이며, 이것이 본 연구의 가장 지속적인 기여이다.

---

# 참고문헌

## 국내 문헌

교육부. (2022). *2022 개정 교육과정 총론*. 교육부.

교육부. (2023). *2028학년도 대학입학제도 개편 시안*. 교육부.

---

## 국외 문헌

Attali, Y., & Burstein, J. (2006). Automated essay scoring with e-rater® V.2. *Journal of Technology, Learning, and Assessment*, *4*(3), 1-30.

Chen, H., & He, B. (2013). Automated essay scoring by maximizing human-machine agreement. In *Proceedings of the 2013 Conference on Empirical Methods in Natural Language Processing (EMNLP 2013)* (pp. 1741-1752). Association for Computational Linguistics.

Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining* (pp. 785-794). ACM. https://doi.org/10.1145/2939672.2939785

Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement*, *20*(1), 37-46. https://doi.org/10.1177/001316446002000104

Dietterich, T. G. (2000). Ensemble methods in machine learning. In *Multiple Classifier Systems: First International Workshop, MCS 2000* (pp. 1-15). Springer. https://doi.org/10.1007/3-540-45014-9_1

Eckes, T. (2011). *Introduction to many-facet Rasch measurement: Analyzing and evaluating rater-mediated assessments*. Peter Lang.

Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. *Annals of Statistics*, *29*(5), 1189-1232. https://doi.org/10.1214/aos/1013203451

Geman, S., Bienenstock, E., & Doursat, R. (1992). Neural networks and the bias/variance dilemma. *Neural Computation*, *4*(1), 1-58. https://doi.org/10.1162/neco.1992.4.1.1

Grabe, W., & Kaplan, R. B. (1996). *Theory and practice of writing: An applied linguistic perspective*. Longman.

Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On calibration of modern neural networks. In *Proceedings of the 34th International Conference on Machine Learning (ICML 2017)* (pp. 1321-1330). PMLR.

Hamp-Lyons, L. (2003). Writing teachers as assessors of writing. In B. Kroll (Ed.), *Exploring the dynamics of second language writing* (pp. 162-189). Cambridge University Press.

Hoerl, A. E., & Kennard, R. W. (1970). Ridge regression: Biased estimation for nonorthogonal problems. *Technometrics*, *12*(1), 55-67. https://doi.org/10.1080/00401706.1970.10488634

International Baccalaureate Organization [IBO]. (2020). *Assessment principles and practices: Quality assessments in a digital age*. International Baccalaureate Organization.

Jordon, J., Szpruch, L., Houssiau, F., Sheridan-Leitner, M., & de Montjoye, Y.-A. (2022). Synthetic data — What, why and how? *Royal Society Open Science*, *9*(9), Article 220269. https://doi.org/10.1098/rsos.220269

Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics*, *33*(1), 159-174. https://doi.org/10.2307/2529310

Li, Z., Zhu, K., Wang, X., & Liu, Z. (2024). From generation to judgment: Opportunities and challenges of LLM-as-a-Judge. arXiv preprint arXiv:2411.16594.

Mizumoto, A., & Eguchi, M. (2023). Exploring the potential of using an AI language model for automated essay scoring. *Research Methods in Applied Linguistics*, *2*(2), Article 100050. https://doi.org/10.1016/j.rmal.2023.100050

OECD. (2019). *OECD future of education and skills 2030: Conceptual learning framework*. OECD Publishing.

Page, E. B. (1966). The imminence of grading essays by computer. *Phi Delta Kappan*, *47*(5), 238-243.

Panickssery, A., Bowman, S. R., & Feng, S. (2024). LLM evaluators recognize and favor their own generations. In *Advances in Neural Information Processing Systems 37 (NeurIPS 2024)*. Curran Associates.

Partnership for 21st Century Learning [P21]. (2015). *Framework for 21st century learning*. Partnership for 21st Century Learning.

Shermis, M. D., & Burstein, J. (Eds.). (2013). *Handbook of automated essay evaluation: Current applications and new directions*. Routledge.

Stureborg, R., Alisa, A., & Surdeanu, M. (2024). Large language models are inconsistent and biased evaluators. arXiv preprint arXiv:2405.01724.

Taghipour, K., & Ng, H. T. (2016). A neural approach to automated essay scoring. In *Proceedings of the 2016 Conference on Empirical Methods in Natural Language Processing (EMNLP 2016)* (pp. 1882-1891). Association for Computational Linguistics. https://doi.org/10.18653/v1/D16-1193

Weigle, S. C. (2002). *Assessing writing*. Cambridge University Press.

Yancey, K. B., Davis, R., Robertson, L., Taczak, K., & Workman, E. (2023). Using GPT-4 for automatic scoring of short-answer items: Exploring accuracy and consistency. *Applied Measurement in Education*, *36*(4), 338-356.

Yang, R., Cao, J., Wen, Z., Wu, Y., & He, X. (2020). Enhancing automated essay scoring performance via fine-tuning pre-trained language models with combination of regression and ranking. In *Findings of the Association for Computational Linguistics: EMNLP 2020* (pp. 1560-1569). Association for Computational Linguistics.

Zheng, L., Chiang, W.-L., Sheng, Y., Zhuang, S., Wu, Z., Zhuang, Y., Lin, Z., Li, Z., Li, D., Xing, E. P., Zhang, H., Gonzalez, J. E., & Stoica, I. (2023). Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. In *Advances in Neural Information Processing Systems 36 (NeurIPS 2023)*. Curran Associates.
