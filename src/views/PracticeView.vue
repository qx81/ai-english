<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { generatePracticeSentence, submitPracticeAnswer } from '../api/practice'
import { getScenes } from '../api/scene'
import { getWordBooks } from '../api/wordBook'
import TopToolbar from '../components/TopToolbar.vue'
import SentencePractice from '../components/SentencePractice.vue'
import StatsPanel from '../components/StatsPanel.vue'
import HistoryDrawer from '../components/HistoryDrawer.vue'

const fallbackScenes = [
  { id: 1, name: '酒店' },
  { id: 2, name: '餐厅' },
  { id: 3, name: '机场' },
  { id: 4, name: '面试' },
]

const fallbackWordBooks = [
  { id: 1, name: 'IELTS', level: 'IELTS' },
  { id: 2, name: 'CET6', level: 'CET6' },
  { id: 3, name: 'TOEFL', level: 'TOEFL' },
]

const fallbackSentences = [
  {
    record_id: 1,
    scene: '酒店',
    word_book: 'IELTS',
    original_sentence: 'I would like to reserve a room for tonight.',
    chinese_sentence: '我想预订一个今晚入住的房间。',
    tokens: [
      { type: 'text', value: 'I' },
      { type: 'blank', blank_id: 1, answer: 'would' },
      { type: 'text', value: 'like' },
      { type: 'text', value: 'to' },
      { type: 'blank', blank_id: 2, answer: 'reserve' },
      { type: 'text', value: 'a' },
      { type: 'blank', blank_id: 3, answer: 'room' },
      { type: 'text', value: 'for' },
      { type: 'blank', blank_id: 4, answer: 'tonight' },
      { type: 'text', value: '.' },
    ],
  },
  {
    record_id: 2,
    scene: '餐厅',
    word_book: 'CET6',
    original_sentence: 'Could you recommend a local specialty?',
    chinese_sentence: '你能推荐一道当地特色菜吗？',
    tokens: [
      { type: 'blank', blank_id: 1, answer: 'Could' },
      { type: 'text', value: 'you' },
      { type: 'blank', blank_id: 2, answer: 'recommend' },
      { type: 'text', value: 'a' },
      { type: 'blank', blank_id: 3, answer: 'local' },
      { type: 'blank', blank_id: 4, answer: 'specialty' },
      { type: 'text', value: '?' },
    ],
  },
  {
    record_id: 3,
    scene: '机场',
    word_book: 'TOEFL',
    original_sentence: 'We need to check in before the flight departs.',
    chinese_sentence: '我们需要在航班起飞前办理登机手续。',
    tokens: [
      { type: 'text', value: 'We' },
      { type: 'blank', blank_id: 1, answer: 'need' },
      { type: 'text', value: 'to' },
      { type: 'blank', blank_id: 2, answer: 'check' },
      { type: 'text', value: 'in' },
      { type: 'blank', blank_id: 3, answer: 'before' },
      { type: 'text', value: 'the' },
      { type: 'blank', blank_id: 4, answer: 'flight' },
      { type: 'blank', blank_id: 5, answer: 'departs' },
      { type: 'text', value: '.' },
    ],
  },
  {
    record_id: 4,
    scene: '面试',
    word_book: 'IELTS',
    original_sentence: 'I believe my experience makes me suitable for this position.',
    chinese_sentence: '我相信我的经验让我适合这个职位。',
    tokens: [
      { type: 'text', value: 'I' },
      { type: 'blank', blank_id: 1, answer: 'believe' },
      { type: 'blank', blank_id: 2, answer: 'my' },
      { type: 'blank', blank_id: 3, answer: 'experience' },
      { type: 'blank', blank_id: 4, answer: 'makes' },
      { type: 'blank', blank_id: 5, answer: 'me' },
      { type: 'blank', blank_id: 6, answer: 'suitable' },
      { type: 'text', value: 'for' },
      { type: 'text', value: 'this' },
      { type: 'blank', blank_id: 7, answer: 'position' },
      { type: 'text', value: '.' },
    ],
  },
]

const fallbackHistory = [
  {
    record_id: 901,
    scene: '酒店',
    word_book: 'IELTS',
    original_sentence: 'I would like to reserve a room for tonight.',
    score: 92,
    accuracy: 92,
    created_at: '2026-06-01 09:20',
  },
  {
    record_id: 902,
    scene: '餐厅',
    word_book: 'CET6',
    original_sentence: 'Could you recommend a local specialty?',
    score: 86,
    accuracy: 86,
    created_at: '2026-05-31 20:14',
  },
  {
    record_id: 903,
    scene: '机场',
    word_book: 'TOEFL',
    original_sentence: 'We need to check in before the flight departs.',
    score: 95,
    accuracy: 95,
    created_at: '2026-05-30 15:42',
  },
]

const scenes = ref(fallbackScenes)
const wordBooks = ref(fallbackWordBooks)
const historyRecords = ref(fallbackHistory)
const selectedBookId = ref(1)
const selectedSceneId = ref(1)
const sceneText = ref('面试现场')
const isHistoryOpen = ref(false)
const hiddenInput = ref(null)
const currentSentence = ref(markSentenceSource(fallbackSentences[0], 'fallback'))
const fallbackIndex = ref(0)
const answers = ref({})
const activeBlankId = ref(null)
const isStarted = ref(false)
const inputCount = ref(0)
const elapsedSeconds = ref(0)
const lastCorrectCount = ref(0)
const lastAccuracy = ref('0%')
const latestResult = ref(null)
const errorMessage = ref('')
const isBootLoading = ref(false)
const isGenerating = ref(false)
const isSubmitting = ref(false)
let timerId = null

const isLoading = computed(() => isBootLoading.value || isGenerating.value || isSubmitting.value)
const blankTokens = computed(() => currentSentence.value.tokens.filter((token) => token.type === 'blank'))

const stats = computed(() => ({
  time: formatTime(elapsedSeconds.value),
  inputCount: inputCount.value,
  wpm: calculateWpm(),
  correctCount: lastCorrectCount.value,
  accuracy: lastAccuracy.value,
}))

onMounted(() => {
  initializePage()
})

async function initializePage() {
  isBootLoading.value = true
  try {
    const [sceneResult, wordBookResult] = await Promise.all([getScenes(), getWordBooks()])
    scenes.value = sceneResult?.length ? sceneResult : fallbackScenes
    wordBooks.value = wordBookResult?.length ? wordBookResult : fallbackWordBooks
    selectedSceneId.value = scenes.value[0]?.id ?? 1
    selectedBookId.value = wordBooks.value[0]?.id ?? 1
    sceneText.value = scenes.value[0]?.name || sceneText.value
    clearError()
  } catch (error) {
    scenes.value = fallbackScenes
    wordBooks.value = fallbackWordBooks
    showError(`${getErrorText(error)}，已使用本地演示数据`)
  } finally {
    isBootLoading.value = false
  }
}

async function startPractice() {
  isStarted.value = true
  latestResult.value = null
  inputCount.value = 0
  elapsedSeconds.value = 0
  lastCorrectCount.value = 0
  lastAccuracy.value = '0%'
  startTimer()
  await loadPracticeSentence({ preferApi: true, advanceFallback: false })
}

async function loadPracticeSentence({ preferApi, advanceFallback }) {
  isGenerating.value = true
  try {
    if (preferApi) {
      const response = await generatePracticeSentence({
        scene_text: sceneText.value,
        scene_id: selectedSceneId.value,
        word_book_id: selectedBookId.value,
      })
      currentSentence.value = markSentenceSource(normalizePracticeSentence(response), 'api')
      if (response.generation_source === 'local') {
        showError('AI 生成暂时不可用，已使用后端本地兜底句子')
      } else {
        clearError()
      }
    } else {
      useFallbackSentence(advanceFallback)
    }
  } catch (error) {
    showError(`${getErrorText(error)}，已切换到本地演示句子`)
    useFallbackSentence(advanceFallback)
  } finally {
    resetCurrentSentence()
    focusHiddenInput()
    isGenerating.value = false
  }
}

function useFallbackSentence(advanceFallback) {
  if (advanceFallback) {
    fallbackIndex.value = (fallbackIndex.value + 1) % fallbackSentences.length
  } else {
    const matchedIndex = fallbackSentences.findIndex((item) => {
      const sceneName = scenes.value.find((scene) => scene.id === selectedSceneId.value)?.name
      const bookName = wordBooks.value.find((book) => book.id === selectedBookId.value)?.name
      return item.scene === sceneName && item.word_book === bookName
    })
    fallbackIndex.value = matchedIndex >= 0 ? matchedIndex : 0
  }

  currentSentence.value = markSentenceSource(fallbackSentences[fallbackIndex.value], 'fallback')
  syncSelectedBySentence(currentSentence.value)
}

function normalizePracticeSentence(sentence) {
  return {
    record_id: sentence.record_id,
    scene: sentence.scene,
    scene_text: sentence.scene_text || sentence.scene || '',
    word_book: sentence.word_book,
    original_sentence: sentence.original_sentence || '',
    chinese_sentence: sentence.chinese_sentence || getFallbackTranslation(sentence.original_sentence),
    generation_source: sentence.generation_source || 'local',
    retrieved_words: sentence.retrieved_words || [],
    used_words: sentence.used_words || [],
    tokens: sentence.tokens || [],
  }
}

function getFallbackTranslation(originalSentence) {
  const translationMap = {
    'I would like to reserve a room for tonight.': '我想预订一个今晚入住的房间。',
    'Could you recommend a local specialty?': '你能推荐一道当地特色菜吗？',
    'We need to check in before the flight departs.': '我们需要在航班起飞前办理登机手续。',
    'I believe my experience makes me suitable for this position.': '我相信我的经验让我适合这个职位。',
  }
  return translationMap[originalSentence] || ''
}

function markSentenceSource(sentence, source) {
  return {
    ...sentence,
    source,
  }
}

function syncSelectedBySentence(sentence) {
  const scene = scenes.value.find((item) => item.name === sentence.scene)
  const book = wordBooks.value.find((item) => item.name === sentence.word_book)
  if (scene) selectedSceneId.value = scene.id
  sceneText.value = sentence.scene_text || sentence.scene || sceneText.value
  if (book) selectedBookId.value = book.id
}

function resetCurrentSentence() {
  answers.value = {}
  activeBlankId.value = blankTokens.value[0]?.blank_id ?? null
}

function startTimer() {
  window.clearInterval(timerId)
  timerId = window.setInterval(() => {
    if (isStarted.value) {
      elapsedSeconds.value += 1
    }
  }, 1000)
}

function focusHiddenInput() {
  nextTick(() => hiddenInput.value?.focus())
}

function selectBlank(blankId) {
  if (!isStarted.value) {
    return
  }
  activeBlankId.value = blankId
  focusHiddenInput()
}

function handleKeydown(event) {
  if (!isStarted.value || !activeBlankId.value || isSubmitting.value || isGenerating.value || latestResult.value) {
    return
  }

  if (event.key === ' ') {
    event.preventDefault()
    if (isAllFilled()) {
      submitSentence()
      return
    }
    moveToNextBlank()
    return
  }

  if (event.key === 'Enter') {
    event.preventDefault()
    submitSentence()
    return
  }

  if (event.key === 'Backspace') {
    event.preventDefault()
    handleBackspace()
    return
  }

  if (event.key.length === 1 && !event.ctrlKey && !event.metaKey && !event.altKey) {
    event.preventDefault()
    answers.value = {
      ...answers.value,
      [activeBlankId.value]: `${answers.value[activeBlankId.value] || ''}${event.key}`,
    }
    inputCount.value += 1
  }
}

function handleBackspace() {
  const currentValue = answers.value[activeBlankId.value] || ''
  if (currentValue.length > 0) {
    answers.value = {
      ...answers.value,
      [activeBlankId.value]: currentValue.slice(0, -1),
    }
    return
  }
  moveToPreviousBlank()
}

function moveToNextBlank() {
  const currentIndex = getActiveBlankIndex()
  const nextBlank = blankTokens.value[currentIndex + 1]
  activeBlankId.value = nextBlank?.blank_id ?? activeBlankId.value
}

function moveToPreviousBlank() {
  const currentIndex = getActiveBlankIndex()
  const previousBlank = blankTokens.value[currentIndex - 1]
  activeBlankId.value = previousBlank?.blank_id ?? activeBlankId.value
}

function getActiveBlankIndex() {
  return blankTokens.value.findIndex((token) => token.blank_id === activeBlankId.value)
}

function isAllFilled() {
  return blankTokens.value.every((token) => answers.value[token.blank_id]?.trim())
}

async function submitSentence() {
  isSubmitting.value = true
  try {
    const result =
      currentSentence.value.source === 'fallback'
        ? calculateFallbackResult()
        : normalizeSubmitResult(
            await submitPracticeAnswer({
              record_id: currentSentence.value.record_id,
              answers: answers.value,
            }),
          )

    applySubmitResult(result)
    appendHistory(result)
  } catch (error) {
    if (hasLocalAnswers()) {
      const result = calculateFallbackResult()
      applySubmitResult(result)
      appendHistory(result)
    } else {
      showError(`${getErrorText(error)}，当前接口句子暂时无法评分`)
      focusHiddenInput()
    }
  } finally {
    isSubmitting.value = false
  }
}

async function loadNextSentence() {
  latestResult.value = null
  await loadPracticeSentence({
    preferApi: currentSentence.value.source !== 'fallback',
    advanceFallback: true,
  })
}

function normalizeSubmitResult(result) {
  return {
    correctCount: result.correct_count,
    totalCount: result.total_count,
    accuracy: result.accuracy,
    exactScore: result.exact_score,
    aiScore: result.ai_score,
    sentenceIsCorrect: result.sentence_is_correct,
    original_sentence: result.original_sentence,
    reconstructed_sentence: result.reconstructed_sentence,
    corrected_sentence: result.corrected_sentence,
    ai_feedback: result.ai_feedback,
    scene: currentSentence.value.scene,
    scene_text: currentSentence.value.scene_text || currentSentence.value.scene,
    word_book: currentSentence.value.word_book,
    score: result.score,
    detail: result.detail,
  }
}

function calculateFallbackResult() {
  const correctCount = blankTokens.value.filter((token) => {
    const userAnswer = (answers.value[token.blank_id] || '').trim().toLowerCase()
    return userAnswer === token.answer?.toLowerCase()
  }).length
  const accuracy = blankTokens.value.length
    ? Math.round((correctCount / blankTokens.value.length) * 100)
    : 0

  return {
    correctCount,
    totalCount: blankTokens.value.length,
    accuracy,
    exactScore: accuracy,
    aiScore: 0,
    sentenceIsCorrect: accuracy >= 80,
    score: accuracy,
    original_sentence: currentSentence.value.original_sentence,
    reconstructed_sentence: reconstructCurrentSentence(),
    corrected_sentence: currentSentence.value.original_sentence,
    ai_feedback: 'AI 评分暂时不可用，本次仅使用填词准确率评分。',
    scene: currentSentence.value.scene,
    scene_text: currentSentence.value.scene_text || currentSentence.value.scene,
    word_book: currentSentence.value.word_book,
  }
}

function reconstructCurrentSentence() {
  const parts = currentSentence.value.tokens
    .map((token) => {
      if (token.type === 'text') return token.value
      if (token.type === 'blank') return answers.value[token.blank_id]
      return ''
    })
    .filter((part) => part && String(part).trim())
  return parts.join(' ').replace(/\s+([.,!?;])/g, '$1')
}

function applySubmitResult(result) {
  lastCorrectCount.value = result.correctCount
  lastAccuracy.value = `${result.accuracy}%`
  latestResult.value = result
  clearError()
}

function hasLocalAnswers() {
  return blankTokens.value.every((token) => typeof token.answer === 'string')
}

function appendHistory(result) {
  historyRecords.value.unshift({
    record_id: Date.now(),
    scene: result.scene,
    scene_text: result.scene_text,
    word_book: result.word_book,
    retrieved_words: currentSentence.value.retrieved_words || [],
    used_words: currentSentence.value.used_words || [],
    original_sentence: result.original_sentence,
    reconstructed_sentence: result.reconstructed_sentence,
    corrected_sentence: result.corrected_sentence,
    ai_feedback: result.ai_feedback,
    exact_score: result.exactScore,
    ai_score: result.aiScore,
    sentence_is_correct: result.sentenceIsCorrect,
    score: result.score ?? result.accuracy,
    accuracy: result.accuracy,
    created_at: formatDateTime(new Date()),
  })
}

function openHistory() {
  isHistoryOpen.value = true
}

function calculateWpm() {
  const minutes = Math.max(elapsedSeconds.value / 60, 1 / 60)
  return Math.round(inputCount.value / 5 / minutes)
}

function formatTime(totalSeconds) {
  const minutes = Math.floor(totalSeconds / 60)
  const seconds = totalSeconds % 60
  return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
}

function formatDateTime(date) {
  const pad = (value) => String(value).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(
    date.getHours(),
  )}:${pad(date.getMinutes())}`
}

function getErrorText(error) {
  return error?.message || '接口请求失败'
}

function showError(message) {
  errorMessage.value = message
}

function clearError() {
  errorMessage.value = ''
}

onBeforeUnmount(() => window.clearInterval(timerId))
</script>

<template>
  <main class="app-shell" @click="focusHiddenInput">
    <TopToolbar
      v-model:book="selectedBookId"
      v-model:scene-text="sceneText"
      :word-books="wordBooks"
      :loading="isLoading"
      @open-history="openHistory"
      @start="startPractice"
    />

    <section class="practice-stage" aria-label="Sentence practice area">
      <div class="stage-marker">
        {{ isLoading ? 'Loading Practice Data' : 'Chapter 14 · Scene Sentence' }}
      </div>

      <div v-if="errorMessage" class="status-banner error">{{ errorMessage }}</div>
      <div v-else-if="isLoading" class="status-banner">正在连接练习服务...</div>

      <SentencePractice
        :sentence="currentSentence"
        :answers="answers"
        :active-blank-id="activeBlankId"
        :is-started="isStarted"
        @select-blank="selectBlank"
        @focus-input="focusHiddenInput"
      />

      <div v-if="currentSentence.scene_text || currentSentence.retrieved_words?.length || currentSentence.used_words?.length" class="rag-panel">
        <div v-if="currentSentence.scene_text" class="rag-row">
          <span>当前场景</span>
          <p>{{ currentSentence.scene_text }}</p>
        </div>
        <div v-if="currentSentence.retrieved_words?.length" class="rag-row">
          <span>检索词</span>
          <div class="rag-tags">
            <span v-for="item in currentSentence.retrieved_words" :key="`${item.word}-${item.word_id}`">
              {{ item.word }}
            </span>
          </div>
        </div>
        <div v-if="currentSentence.used_words?.length" class="rag-row">
          <span>使用词</span>
          <div class="rag-tags strong">
            <span v-for="word in currentSentence.used_words" :key="word">{{ word }}</span>
          </div>
        </div>
      </div>

      <div v-if="false && latestResult" class="result-panel">
        <span>本句结果</span>
        <strong>{{ latestResult.accuracy }}%</strong>
        <p>
          正确 {{ latestResult.correctCount }}/{{ latestResult.totalCount }} ·
          {{ latestResult.original_sentence }}
        </p>
      </div>

      <div v-if="latestResult" class="result-panel grading-panel">
        <div class="grading-head">
          <span>AI 评分结果</span>
          <strong>{{ latestResult.score }}</strong>
        </div>

        <div class="grading-metrics">
          <div>
            <span>填空准确率</span>
            <strong>{{ latestResult.exactScore }}%</strong>
          </div>
          <div>
            <span>AI 评分</span>
            <strong>{{ latestResult.aiScore }}%</strong>
          </div>
          <div>
            <span>句子判断</span>
            <strong>{{ latestResult.sentenceIsCorrect ? '正确' : '需修改' }}</strong>
          </div>
        </div>

        <div class="grading-copy">
          <span>标准句子</span>
          <p>{{ latestResult.original_sentence }}</p>
          <span>你的句子</span>
          <p>{{ latestResult.reconstructed_sentence }}</p>
          <span>建议句子</span>
          <p>{{ latestResult.corrected_sentence }}</p>
          <span>AI 反馈</span>
          <p>{{ latestResult.ai_feedback }}</p>
        </div>

        <button class="next-sentence-button" type="button" :disabled="isLoading" @click.stop="loadNextSentence">
          下一句
        </button>
      </div>

      <input
        ref="hiddenInput"
        class="hidden-typing-input"
        type="text"
        autocomplete="off"
        aria-label="Hidden typing input"
        @keydown="handleKeydown"
      />
    </section>

    <StatsPanel :stats="stats" />

    <HistoryDrawer
      :open="isHistoryOpen"
      :records="historyRecords"
      :scenes="scenes"
      :word-books="wordBooks"
      @close="isHistoryOpen = false"
    />
  </main>
</template>
