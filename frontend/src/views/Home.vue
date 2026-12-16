<template>
  <div class="home">
    <form class="card" @submit.prevent="submit('full')">
      <h2>为目标职位准备申请材料</h2>
      <label for="api-key">Gemini API Key</label>
      <div class="key-row">
        <input id="api-key" v-model="apiKey" :type="showKey ? 'text' : 'password'" autocomplete="off" spellcheck="false" placeholder="填写 API Key，或使用服务器已配置的 Key" :disabled="loading" />
        <button type="button" class="secondary" @click="showKey = !showKey" :aria-pressed="showKey">{{ showKey ? '隐藏' : '显示' }}</button>
        <button type="button" class="secondary" @click="apiKey = ''" :disabled="loading">清除</button>
      </div>
      <p class="hint">Key 仅保留在当前页面内存中，用于本次请求，不保存到浏览器。简历和职位描述将发送给 Gemini。</p>
      <label for="cv-file">上传简历</label>
      <input id="cv-file" type="file" accept=".txt,.docx,.pdf" @change="selectFile" :disabled="loading" />
      <p class="hint">支持 TXT、DOCX、可提取文字的 PDF，最大 10 MB。</p>
      <label for="job-description">Job Description · 职位描述</label>
      <textarea id="job-description" v-model="jobDescription" rows="8" maxlength="30000" :disabled="loading" placeholder="粘贴职位职责、必备技能和任职要求，以生成针对性简历和 Cover Letter。" />
      <p class="hint">目标匹配度 ≥98%。按职位要求逐项评估，完全满足计 1 分、部分满足计 0.5 分。结果是 AI 估算，不代表招聘系统评分；不会添加原简历中不存在的经历。</p>
      <div class="actions">
        <button :disabled="loading || !selectedFile" type="submit">生成简历 + Cover Letter</button>
        <button :disabled="loading || !selectedFile" type="button" class="secondary" @click="submit('analyze')">仅分析匹配度</button>
      </div>
      <p v-if="loading" role="status" class="notice">正在分析并生成材料，最多进行两轮优化，可能需要几分钟…</p>
      <p v-if="error" role="alert" class="error">{{ error }}</p>
    </form>

    <section v-if="result" class="card" aria-live="polite">
      <h2>评估结果</h2>
      <div v-if="result.before_match" class="scores">
        <div><span>原简历匹配度</span><strong>{{ result.before_match.score }}%</strong></div>
        <div v-if="result.after_match"><span>优化后匹配度</span><strong>{{ result.after_match.score }}%</strong></div>
        <div v-if="result.after_match"><span>目标 98%</span><strong class="status">{{ result.target_met ? '已达到评估目标' : '尚未达到目标' }}</strong></div>
      </div>
      <p v-if="result.after_match && !result.target_met" class="notice">已完成 {{ result.attempts }} 轮优化。以下未满足要求需要真实经历或技能支持，不能仅靠改写达到 98%。</p>
      <p class="document">{{ result.feedback }}</p>
      <details v-if="assessment" open>
        <summary>逐项要求、证据与缺口</summary>
        <article v-for="item in assessment.evidence" :key="item.requirement_index" class="requirement">
          <strong>{{ statusLabels[item.status] }} · {{ item.requirement }}</strong>
          <p v-if="item.original_evidence">原始证据：{{ item.original_evidence }}</p>
          <p v-if="item.resume_evidence">当前简历：{{ item.resume_evidence }}</p>
          <p v-if="item.gap">缺口 / 建议：{{ item.gap }}</p>
        </article>
      </details>
      <template v-if="result.optimized_text">
        <h3>优化后的简历</h3>
        <div class="actions"><a :href="result.downloads.cv_docx" download>下载 Word</a><a :href="result.downloads.cv_tex" download>下载 LaTeX</a></div>
        <pre class="document">{{ result.optimized_text }}</pre>
        <h3>Cover Letter · 求职信</h3>
        <div class="actions"><a :href="result.downloads.cover_letter_docx" download>下载 Word</a><a :href="result.downloads.cover_letter_txt" download>下载 TXT</a><a :href="result.downloads.cover_letter_tex" download>下载 LaTeX</a></div>
        <pre class="document">{{ result.cover_letter }}</pre>
        <h3>Overleaf 项目</h3>
        <p class="hint">下载 ZIP 并在 Overleaf 中选择「New Project → Upload Project」，编译器选择 XeLaTeX。main.tex 是简历，将主文档切换为 cover_letter.tex 可编译求职信。</p>
        <div class="actions"><a :href="result.downloads.overleaf_zip" download>下载 Overleaf ZIP</a></div>
        <details><summary>查看简历 LaTeX 代码</summary><pre class="code">{{ result.latex }}</pre></details>
        <details><summary>查看求职信 LaTeX 代码</summary><pre class="code">{{ result.cover_letter_latex }}</pre></details>
      </template>
    </section>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import axios from 'axios'

const selectedFile = ref(null)
const apiKey = ref('')
const showKey = ref(false)
const jobDescription = ref('')
const loading = ref(false)
const error = ref('')
const result = ref(null)
const assessment = computed(() => result.value?.after_match || result.value?.before_match)
const statusLabels = { met: '满足', partial: '部分满足', missing: '未满足' }

function selectFile(event) {
  selectedFile.value = null
  result.value = null
  error.value = ''
  const file = event.target.files?.[0]
  if (!file) return
  if (!/\.(txt|docx|pdf)$/i.test(file.name) || file.size > 10 * 1024 * 1024) {
    error.value = '请上传不超过 10 MB 的 TXT、DOCX 或 PDF。'
    event.target.value = ''
    return
  }
  selectedFile.value = file
}

async function submit(action) {
  if (!selectedFile.value || loading.value) return
  error.value = ''
  result.value = null
  loading.value = true
  const form = new FormData()
  form.append('file', selectedFile.value)
  form.append('job_description', jobDescription.value.trim())
  form.append('api_key', apiKey.value.trim())
  try {
    const response = await axios.post(`/api/cv/${action}`, form)
    result.value = response.data
  } catch (err) {
    const detail = err.response?.data?.detail
    error.value = typeof detail === 'string' ? detail : '请求失败，请检查网络及输入后重试。'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.card { background: white; border-radius: 14px; padding: 28px; margin-bottom: 24px; box-shadow: 0 2px 8px #0000000d; }
h2 { margin-bottom: 20px; font-size: 22px; } h3 { margin-top: 28px; }
label { display: block; font-weight: 600; margin: 20px 0 8px; }
input, textarea { width: 100%; padding: 12px; border: 1px solid #b7c5d6; border-radius: 8px; font: inherit; }
textarea { resize: vertical; } .key-row { display: flex; gap: 8px; } .key-row input { min-width: 0; }
.hint { color: #536479; font-size: 13px; line-height: 1.7; margin-top: 8px; }
.actions { display: flex; flex-wrap: wrap; gap: 12px; margin: 18px 0; }
button, a { background: #1763bc; color: white; padding: 11px 16px; border: 0; border-radius: 8px; font: inherit; cursor: pointer; text-decoration: none; }
button:disabled { opacity: .5; cursor: wait; } .secondary { background: #eaf1fa; color: #174675; white-space: nowrap; }
.error { background: #fef2f2; color: #a82020; padding: 14px; border-radius: 8px; }
.notice { background: #fff6dc; padding: 14px; border-radius: 8px; line-height: 1.7; }
.scores { display: flex; flex-wrap: wrap; gap: 24px; margin-bottom: 20px; }
.scores span { display: block; color: #536479; } .scores strong { display: block; font-size: 32px; color: #174675; margin-top: 8px; } .scores .status { font-size: 20px; }
.document { white-space: pre-wrap; overflow-wrap: anywhere; font: inherit; line-height: 1.8; margin: 20px 0; }
summary { cursor: pointer; padding: 14px 0; font-weight: 600; }
.requirement { border-top: 1px solid #e0e7ef; padding: 14px 0; line-height: 1.7; } .requirement p { color: #536479; overflow-wrap: anywhere; }
.code { background: #f1f5f9; padding: 16px; overflow-x: auto; font-size: 12px; }
@media (max-width: 600px) { .card { padding: 18px; } .key-row { flex-wrap: wrap; } }
</style>
