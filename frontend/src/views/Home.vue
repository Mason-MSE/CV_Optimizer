<template>
  <div class="home">
    <div class="upload-card" v-if="!loading && !result">
      <div class="upload-zone" @drop.prevent="handleDrop" @dragover.prevent
        :class="{ 'drag-over': dragging }" @dragenter="dragging = true" @dragleave="dragging = false">
        <input type="file" ref="fileInput" accept=".txt,.docx,.pdf" @change="handleFileSelect" hidden />
        <div class="upload-icon">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#1a73e8" stroke-width="1.5">
            <path d="M12 16V4m0 0L8 8m4-4l4 4" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M4 16v2a2 2 0 002 2h12a2 2 0 002-2v-2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <p class="upload-text" v-if="!selectedFile">Drag & drop your CV here, or <a href="#" @click.prevent="$refs.fileInput.click()">browse</a></p>
        <p class="upload-text" v-else>{{ selectedFile.name }}</p>
        <p class="upload-hint">Supports TXT, DOCX, PDF</p>
      </div>
      <div class="actions" v-if="selectedFile">
        <button class="btn btn-primary" @click="analyze">Analyze CV</button>
        <button class="btn btn-secondary" @click="optimize">Optimize CV</button>
        <button class="btn btn-accent" @click="fullAnalysis">Full Analysis</button>
      </div>
      <div class="error" v-if="error">{{ error }}</div>
    </div>

    <div class="loading" v-if="loading">
      <div class="spinner"></div>
      <p>{{ loadingText }}</p>
    </div>

    <div class="result" v-if="result">
      <div class="result-header">
        <h2>{{ resultTitle }}</h2>
        <button class="btn btn-outline" @click="reset">Upload Another CV</button>
      </div>
      <div class="feedback" v-if="result.feedback" v-html="renderedFeedback"></div>
      <div class="optimized-section" v-if="result.downloadUrl || result.optimizedText">
        <h3>Optimized CV</h3>
        <div v-if="result.downloadUrl">
          <a :href="result.downloadUrl" class="btn btn-primary download-btn" download>Download Optimized CV (DOCX)</a>
        </div>
        <div class="optimized-text" v-if="result.optimizedText" v-html="renderedOptimized"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import axios from 'axios'
import { marked } from 'marked'

const fileInput = ref(null)
const selectedFile = ref(null)
const dragging = ref(false)
const loading = ref(false)
const loadingText = ref('')
const result = ref(null)
const resultTitle = ref('')
const error = ref('')

const renderedFeedback = computed(() => {
  return result.value?.feedback ? marked(result.value.feedback) : ''
})

const renderedOptimized = computed(() => {
  return result.value?.optimizedText ? marked(result.value.optimizedText.replace(/\n/g, '  \n')) : ''
})

function handleDrop(e) {
  dragging.value = false
  const file = e.dataTransfer.files[0]
  if (file) validateAndSet(file)
}

function handleFileSelect(e) {
  const file = e.target.files[0]
  if (file) validateAndSet(file)
}

function validateAndSet(file) {
  error.value = ''
  const ext = '.' + file.name.split('.').pop().toLowerCase()
  if (!['.txt', '.docx', '.pdf'].includes(ext)) {
    error.value = 'Invalid file type. Please upload a TXT, DOCX, or PDF file.'
    return
  }
  selectedFile.value = file
}

async function analyze() {
  await submit('/api/cv/analyze', 'Analyzing your CV...', 'Analysis Results')
}

async function optimize() {
  await submit('/api/cv/optimize', 'Optimizing your CV...', 'Optimization Results')
}

async function fullAnalysis() {
  await submit('/api/cv/full', 'Performing full analysis...', 'Full Analysis Results')
}

async function submit(url, text, title) {
  if (!selectedFile.value) return
  loading.value = true
  loadingText.value = text
  error.value = ''
  result.value = null

  const form = new FormData()
  form.append('file', selectedFile.value)

  try {
    const res = await axios.post(url, form)
    if (url === '/api/cv/optimize') {
      const disposition = res.headers['content-disposition']
      let filename = 'optimized_cv.docx'
      if (disposition) {
        const match = disposition.match(/filename="?(.+?)"?$/)
        if (match) filename = match[1]
      }
      const blob = new Blob([res.data], { type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' })
      const link = document.createElement('a')
      link.href = URL.createObjectURL(blob)
      link.download = filename
      link.click()
      URL.revokeObjectURL(link.href)
      result.value = {
        feedback: 'Your optimized CV has been downloaded as a DOCX file.',
        downloadUrl: null,
        optimizedText: null
      }
    } else {
      result.value = res.data
      if (result.value.download_url) {
        result.value.downloadUrl = result.value.download_url
      }
    }
    resultTitle.value = title
  } catch (err) {
    error.value = err.response?.data?.detail || 'An error occurred. Please try again.'
  } finally {
    loading.value = false
  }
}

function reset() {
  result.value = null
  selectedFile.value = null
  error.value = ''
}
</script>

<style scoped>
.upload-card {
  background: #fff;
  border-radius: 12px;
  padding: 40px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.upload-zone {
  border: 2px dashed #d0d5dd;
  border-radius: 8px;
  padding: 48px 24px;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s;
}

.upload-zone:hover, .upload-zone.drag-over {
  border-color: #1a73e8;
  background: #f0f7ff;
}

.upload-icon {
  margin-bottom: 16px;
}

.upload-text {
  font-size: 16px;
  color: #333;
  margin-bottom: 8px;
}

.upload-text a {
  color: #1a73e8;
  text-decoration: underline;
}

.upload-hint {
  font-size: 12px;
  color: #888;
}

.actions {
  display: flex;
  gap: 12px;
  margin-top: 24px;
  flex-wrap: wrap;
}

.btn {
  padding: 10px 24px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  text-decoration: none;
  display: inline-block;
}

.btn-primary {
  background: #1a73e8;
  color: #fff;
}
.btn-primary:hover {
  background: #1557b0;
}

.btn-secondary {
  background: #34a853;
  color: #fff;
}
.btn-secondary:hover {
  background: #2d8f47;
}

.btn-accent {
  background: #ea4335;
  color: #fff;
}
.btn-accent:hover {
  background: #c5221f;
}

.btn-outline {
  background: transparent;
  color: #1a73e8;
  border: 1px solid #1a73e8;
}
.btn-outline:hover {
  background: #f0f7ff;
}

.error {
  margin-top: 16px;
  padding: 12px;
  background: #fef2f2;
  color: #dc2626;
  border-radius: 8px;
  font-size: 14px;
}

.loading {
  text-align: center;
  padding: 80px 24px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #e5e7eb;
  border-top: 4px solid #1a73e8;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  margin: 0 auto 16px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading p {
  color: #666;
  font-size: 16px;
}

.result {
  background: #fff;
  border-radius: 12px;
  padding: 32px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  flex-wrap: wrap;
  gap: 12px;
}

.result-header h2 {
  font-size: 22px;
  color: #111;
}

.feedback {
  line-height: 1.7;
  font-size: 15px;
}

.feedback :deep(h1), .feedback :deep(h2), .feedback :deep(h3) {
  margin-top: 20px;
  margin-bottom: 10px;
  color: #111;
}

.feedback :deep(h2) {
  font-size: 18px;
  border-bottom: 1px solid #e5e7eb;
  padding-bottom: 6px;
}

.feedback :deep(h3) {
  font-size: 16px;
}

.feedback :deep(p) {
  margin-bottom: 12px;
}

.feedback :deep(ul), .feedback :deep(ol) {
  margin-bottom: 12px;
  padding-left: 24px;
}

.feedback :deep(li) {
  margin-bottom: 4px;
}

.feedback :deep(strong) {
  color: #111;
}

.optimized-section {
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid #e5e7eb;
}

.optimized-section h3 {
  font-size: 18px;
  margin-bottom: 16px;
  color: #111;
}

.download-btn {
  margin-bottom: 20px;
}

.optimized-text {
  background: #f9fafb;
  border-radius: 8px;
  padding: 20px;
  font-size: 14px;
  line-height: 1.6;
  white-space: pre-wrap;
}
</style>
