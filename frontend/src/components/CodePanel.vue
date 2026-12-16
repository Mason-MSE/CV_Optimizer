<template>
  <section class="code-panel">
    <div class="code-bar">
      <div><span class="code-dot"></span><strong>{{ filename }}</strong><span class="code-meta">完整 LaTeX 源码 · {{ code.split('\n').length }} 行</span></div>
      <button type="button" class="copy-button" @click="copyCode">{{ copied ? '✓ 已复制完整代码' : '⧉ 复制完整代码' }}</button>
    </div>
    <textarea ref="source" :value="code" readonly spellcheck="false" :aria-label="`${filename} 完整 LaTeX 代码`" class="source-code" />
    <div class="code-footer"><span>从 \documentclass 到 \end{document}，直接粘贴即可使用。</span><span role="status">{{ message || 'Overleaf · XeLaTeX' }}</span></div>
  </section>
</template>

<script setup>
import { ref, onBeforeUnmount } from 'vue'
const props = defineProps({ code: { type: String, required: true }, filename: { type: String, required: true } })
const source = ref(null)
const copied = ref(false)
const message = ref('')
let timer
async function copyCode() {
  clearTimeout(timer)
  copied.value = false
  message.value = ''
  try {
    if (!navigator.clipboard?.writeText) throw new Error('Clipboard unavailable')
    await navigator.clipboard.writeText(props.code)
    copied.value = true
  } catch {
    source.value.focus()
    source.value.select()
    // Support browsers where the Clipboard API is disabled or unavailable.
    try { copied.value = document.execCommand('copy') } catch { copied.value = false }
    if (!copied.value) message.value = '已选中完整代码，请按 Ctrl+C / ⌘C 复制。'
  }
  if (copied.value) message.value = '完整代码已复制到剪贴板'
  timer = setTimeout(() => { copied.value = false; message.value = '' }, 3500)
}
onBeforeUnmount(() => clearTimeout(timer))
</script>
