<template>
  <div>
    <section class="hero">
      <div class="hero-copy"><div class="eyebrow"><span></span> YOUR NEXT CHAPTER</div><h1>你的经历，<br>值得更好的<span class="accent-word">表达。</span></h1><p>从一份简历，到一套有针对性的申请材料。<br>连接目标职位，让你的能力清晰呈现。</p><div class="hero-tags"><span>职位匹配分析</span><span>定制求职信</span><span>Overleaf 就绪</span></div></div>
      <div class="hero-art" aria-hidden="true"><div class="art-orbit"></div><div class="floating-label"><span>✦</span> A better fit. A clearer story.</div><div class="resume-paper"><div class="paper-kicker">YOUR NAME</div><div class="paper-role">YOUR NEXT OPPORTUNITY</div><div class="paper-contact"></div><div class="paper-section">PROFESSIONAL PROFILE</div><div class="paper-lines"><i></i><i></i><i></i></div><div class="paper-section">EXPERIENCE</div><div class="paper-job"></div><div class="paper-lines"><i></i><i></i><i></i></div><div class="paper-section">CORE EXPERTISE</div><div class="paper-chips"><i></i><i></i><i></i></div></div><div class="template-badge"><span>↗</span><div>Designed to stand out<small>Navy & Teal · LaTeX Template</small></div></div></div>
    </section>

    <form class="workspace" @submit.prevent="submit('full')">
      <aside class="setup-column">
        <section class="panel settings-panel"><div class="panel-eyebrow">WORKSPACE SETTINGS</div><h2>连接你的 AI 助手 <span class="tiny-badge">GEMINI</span></h2><label for="api-key">API Key</label><div class="key-field"><input id="api-key" v-model="apiKey" :type="showKey ? 'text' : 'password'" autocomplete="off" spellcheck="false" placeholder="输入 Gemini API Key" :disabled="loading" /><button type="button" class="key-toggle" @click="showKey = !showKey" :aria-pressed="showKey">{{ showKey ? '隐藏' : '显示' }}</button></div><div class="field-foot"><span>仅在当前页面临时使用</span><button type="button" class="text-button" @click="apiKey = ''" :disabled="loading">清除 Key</button></div><p class="subtle">留空可使用服务器配置。简历与职位描述会发送至 Gemini 进行处理。</p></section>
        <section class="template-card"><div class="template-icon">Aa<span>01</span></div><div class="panel-eyebrow">YOUR SIGNATURE TEMPLATE</div><h3>经典，从细节开始。</h3><p>海军蓝标题、青绿分隔线、紧凑双栏履历。沿用你提供的专业简历版式。</p><div class="template-specs"><span>A4 / 10pt</span><span>中英双语</span><span>XeLaTeX</span></div></section>
        <div class="privacy-note"><span>◇</span><p>以真实经历为基础优化。<br>保留事实，让表达更有力量。</p></div>
      </aside>

      <section class="panel input-panel"><div class="section-heading"><div><div class="panel-eyebrow">LET’S BUILD YOUR APPLICATION</div><h2>从这里开始</h2></div><span class="step-count">01 — 02</span></div>
        <div class="field-heading"><label for="cv-file"><span class="step-number">01</span> 添加你的简历</label><span>TXT / DOCX / PDF</span></div>
        <label class="upload-area" :class="{ 'has-file': selectedFile, 'dragging': dragging }" @dragover.prevent="dragging = !loading" @dragleave.prevent="dragging = false" @drop.prevent="handleDrop"><input id="cv-file" type="file" accept=".txt,.docx,.pdf" @change="selectFile" :disabled="loading" /><span class="upload-symbol">{{ selectedFile ? '✓' : '↑' }}</span><strong>{{ selectedFile ? selectedFile.name : '拖入简历，或点击选择文件' }}</strong><span>{{ selectedFile ? `${(selectedFile.size / 1024).toFixed(1)} KB · 点击更换文件` : '可提取文字的文件 · 最大 10 MB' }}</span></label>
        <div class="field-heading jd-heading"><label for="job-description"><span class="step-number">02</span> 告诉我们你的目标职位</label><span>JOB DESCRIPTION</span></div>
        <textarea id="job-description" v-model="jobDescription" rows="8" maxlength="30000" :disabled="loading" placeholder="粘贴职位描述…&#10;&#10;包含工作职责、任职要求和技能偏好，可以获得更有针对性的优化结果。" />
        <div class="field-foot"><span>选填 · 留空将生成通用申请材料</span><span>{{ jobDescription.length.toLocaleString() }} / 30,000</span></div>
        <div class="target-note"><div class="target-icon">◎</div><p><strong>以 98% 匹配度为优化目标</strong><span>逐项评估职位要求，最多优化两轮。实际分数取决于你的经历，不会为达标编造资历。</span></p></div>
        <div class="submit-row"><button :disabled="loading || !selectedFile" type="submit" class="primary-button">{{ loading ? '正在准备你的申请材料…' : '生成我的申请材料' }} <span v-if="!loading">↗</span></button><button :disabled="loading || !selectedFile" type="button" class="secondary-button" @click="submit('analyze')">仅分析匹配度</button></div>
        <div v-if="loading" role="status" class="progress-note"><span class="spinner"></span>正在阅读经历、评估职位并优化表达，请稍候。可能需要几分钟。</div><p v-if="error" role="alert" class="error">{{ error }}</p>
      </section>
    </form>

    <section v-if="result" class="results" aria-live="polite">
      <div class="results-heading"><div><div class="eyebrow">YOUR APPLICATION, REFINED</div><h2>下一站，准备就绪。</h2></div><a v-if="result.downloads" :href="result.downloads.overleaf_zip" class="secondary-button" download>↓ 下载 Overleaf 项目</a></div>
      <div v-if="result.before_match" class="score-grid"><div class="score-card"><span>原简历匹配度</span><strong>{{ result.before_match.score }}<small>%</small></strong><div class="score-track"><i :style="{ width: `${result.before_match.score}%` }"></i></div></div><div v-if="result.after_match" class="score-card score-highlight"><span>优化后匹配度</span><strong>{{ result.after_match.score }}<small>%</small></strong><div class="score-track"><i :style="{ width: `${result.after_match.score}%` }"></i></div></div><div class="score-card score-context"><span>真实经历 · 有据可循</span><h3>{{ result.after_match ? (result.target_met ? '已达到评估目标' : '看清优势，也看清差距。') : '找到你的下一步。' }}</h3><p>AI 估算，不代表招聘系统评分。每项要求等权：满足 1 分，部分满足 0.5 分。</p></div></div>
      <p v-if="result.after_match && !result.target_met" class="notice">已完成 {{ result.attempts }} 轮优化，尚未达到 98%。未满足要求需要真实经历或技能支持，可在下方查看具体缺口。</p>
      <section class="panel assessment-panel"><div class="panel-eyebrow">INSIGHTS & EVIDENCE</div><h3>让每一项匹配都有依据</h3><p class="document feedback-text">{{ result.feedback }}</p><details v-if="assessment"><summary>查看 {{ assessment.evidence.length }} 项职位要求的证据与建议 <span>＋</span></summary><article v-for="item in assessment.evidence" :key="item.requirement_index" class="requirement"><div><span class="status-pill" :class="item.status">{{ statusLabels[item.status] }}</span><strong>{{ item.requirement }}</strong></div><p v-if="item.original_evidence">原始证据：{{ item.original_evidence }}</p><p v-if="item.resume_evidence">当前简历：{{ item.resume_evidence }}</p><p v-if="item.gap">缺口 / 建议：{{ item.gap }}</p></article></details></section>
      <section v-if="result.optimized_text" class="panel output-panel"><div class="output-nav" role="tablist" aria-label="申请材料"><button v-for="item in outputTabs" :key="item.id" :id="`tab-${item.id}`" type="button" role="tab" :aria-controls="`panel-${item.id}`" :aria-selected="activeTab === item.id" :class="{ active: activeTab === item.id }" @click="activeTab = item.id">{{ item.label }}</button></div>
        <div v-if="activeTab === 'cv'" id="panel-cv" role="tabpanel" aria-labelledby="tab-cv"><div class="output-heading"><div><span class="panel-eyebrow">TAILORED RESUME</span><h3>你的专属简历</h3></div><div class="download-actions"><a :href="result.downloads.cv_docx" download>↓ Word</a><a :href="result.downloads.cv_tex" download>↓ LaTeX</a></div></div><pre class="document document-preview">{{ result.optimized_text }}</pre></div>
        <div v-if="activeTab === 'letter'" id="panel-letter" role="tabpanel" aria-labelledby="tab-letter"><div class="output-heading"><div><span class="panel-eyebrow">A PERSONAL INTRODUCTION</span><h3>Cover Letter · 求职信</h3></div><div class="download-actions"><a :href="result.downloads.cover_letter_docx" download>↓ Word</a><a :href="result.downloads.cover_letter_txt" download>↓ TXT</a></div></div><pre class="document document-preview">{{ result.cover_letter }}</pre></div>
        <div v-if="activeTab === 'latex'" id="panel-latex" role="tabpanel" aria-labelledby="tab-latex"><div class="output-heading"><div><span class="panel-eyebrow">READY FOR OVERLEAF</span><h3>完整代码，一键带走。</h3></div><a class="text-link" :href="result.downloads.overleaf_zip" download>↓ 下载 ZIP</a></div><p class="latex-instructions">复制完整代码至 Overleaf，选择 <strong>XeLaTeX</strong> 编译。或上传 ZIP 项目：main.tex 为简历，cover_letter.tex 为求职信。</p><CodePanel :code="result.latex" filename="main.tex" /><CodePanel :code="result.cover_letter_latex" filename="cover_letter.tex" /><div class="download-actions"><a :href="result.downloads.cv_tex" download>↓ 简历 .tex</a><a :href="result.downloads.cover_letter_tex" download>↓ 求职信 .tex</a></div></div>
      </section>
    </section>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import axios from 'axios'
import CodePanel from '../components/CodePanel.vue'
const selectedFile = ref(null)
const apiKey = ref('')
const showKey = ref(false)
const jobDescription = ref('')
const loading = ref(false)
const dragging = ref(false)
const error = ref('')
const result = ref(null)
const activeTab = ref('cv')
const outputTabs = [{ id: 'cv', label: '01  优化简历' }, { id: 'letter', label: '02  Cover Letter' }, { id: 'latex', label: '03  LaTeX 代码' }]
const assessment = computed(() => result.value?.after_match || result.value?.before_match)
const statusLabels = { met: '满足', partial: '部分满足', missing: '未满足' }
function setFile(file) {
  if (loading.value) return
  selectedFile.value = null
  result.value = null
  error.value = ''
  if (!file) return
  if (!/\.(txt|docx|pdf)$/i.test(file.name) || file.size > 10 * 1024 * 1024) {
    error.value = '请上传不超过 10 MB 的 TXT、DOCX 或 PDF。'
    return
  }
  selectedFile.value = file
}
function selectFile(event) { setFile(event.target.files?.[0]); event.target.value = '' }
function handleDrop(event) { dragging.value = false; setFile(event.dataTransfer.files?.[0]) }
async function submit(action) {
  if (!selectedFile.value || loading.value) return
  error.value = ''
  result.value = null
  loading.value = true
  activeTab.value = 'cv'
  const form = new FormData()
  form.append('file', selectedFile.value)
  form.append('job_description', jobDescription.value.trim())
  form.append('api_key', apiKey.value.trim())
  try { result.value = (await axios.post(`/api/cv/${action}`, form)).data }
  catch (err) { const detail = err.response?.data?.detail; error.value = typeof detail === 'string' ? detail : '请求失败，请检查网络及输入后重试。' }
  finally { loading.value = false }
}
</script>
