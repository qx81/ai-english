<script setup>
import { computed, reactive, ref, watch } from 'vue'
import { deleteHistory, getHistory } from '../api/history'
import HistoryCard from './HistoryCard.vue'
import HistoryFilters from './HistoryFilters.vue'

const props = defineProps({
  open: {
    type: Boolean,
    required: true,
  },
  records: {
    type: Array,
    required: true,
  },
  loading: {
    type: Boolean,
    default: false,
  },
  scenes: {
    type: Array,
    default: () => [],
  },
  wordBooks: {
    type: Array,
    default: () => [],
  },
})

defineEmits(['close'])

const pageSize = 10
const page = ref(1)
const total = ref(0)
const localLoading = ref(false)
const errorMessage = ref('')
const localRecords = ref([])
const expandedId = ref(null)
const deletingIds = ref(new Set())
const filters = reactive(createEmptyFilters())

const isLoading = computed(() => props.loading || localLoading.value)
const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))

watch(
  () => props.open,
  (open) => {
    if (open) {
      loadHistory(1)
    }
  },
)

watch(
  () => props.records,
  (records) => {
    if (!localRecords.value.length) {
      localRecords.value = records
      total.value = records.length
    }
  },
  { immediate: true },
)

function createEmptyFilters() {
  return {
    keyword: '',
    scene_id: '',
    word_book_id: '',
    min_score: '',
    start_date: '',
    end_date: '',
  }
}

function updateFilters(nextFilters) {
  Object.assign(filters, nextFilters)
}

async function loadHistory(nextPage = page.value) {
  page.value = nextPage
  localLoading.value = true
  errorMessage.value = ''
  expandedId.value = null

  try {
    const response = await getHistory({
      page: page.value,
      page_size: pageSize,
      ...filters,
    })
    localRecords.value = normalizeHistoryList(response.list || [])
    total.value = response.total ?? localRecords.value.length
  } catch (error) {
    errorMessage.value = error?.message || '历史记录加载失败'
    localRecords.value = props.records
    total.value = props.records.length
  } finally {
    localLoading.value = false
  }
}

function resetFilters() {
  Object.assign(filters, createEmptyFilters())
  loadHistory(1)
}

function goPrevious() {
  if (page.value > 1) {
    loadHistory(page.value - 1)
  }
}

function goNext() {
  if (page.value < totalPages.value) {
    loadHistory(page.value + 1)
  }
}

function toggleRecord(recordId) {
  expandedId.value = expandedId.value === recordId ? null : recordId
}

async function deleteRecord(recordId) {
  if (deletingIds.value.has(recordId)) {
    return
  }

  const confirmed = window.confirm('确定要删除这条历史记录吗？')
  if (!confirmed) {
    return
  }

  deletingIds.value = new Set(deletingIds.value).add(recordId)
  errorMessage.value = ''

  try {
    await deleteHistory(recordId)
    if (expandedId.value === recordId) {
      expandedId.value = null
    }
    const nextPage = localRecords.value.length === 1 && page.value > 1 ? page.value - 1 : page.value
    await loadHistory(nextPage)
  } catch (error) {
    errorMessage.value = error?.message || '删除历史记录失败'
  } finally {
    const nextDeletingIds = new Set(deletingIds.value)
    nextDeletingIds.delete(recordId)
    deletingIds.value = nextDeletingIds
  }
}

function normalizeHistoryList(list) {
  return list.map((item) => ({
    record_id: item.record_id ?? item.id,
    scene: item.scene_text || item.scene,
    scene_text: item.scene_text,
    scene_id: item.scene_id,
    word_book: item.word_book,
    word_book_id: item.word_book_id,
    original_sentence: item.original_sentence,
    retrieved_words: item.retrieved_words || [],
    used_words: item.used_words || [],
    reconstructed_sentence: item.reconstructed_sentence,
    corrected_sentence: item.corrected_sentence,
    ai_feedback: item.ai_feedback,
    exact_score: item.exact_score,
    ai_score: item.ai_score,
    sentence_is_correct: item.sentence_is_correct,
    user_answers: item.user_answers || {},
    score: item.score ?? item.accuracy,
    accuracy: item.accuracy,
    created_at: item.created_at,
    detail: item.detail || {},
  }))
}
</script>

<template>
  <Teleport to="body">
    <div v-if="open" class="drawer-backdrop" @click="$emit('close')"></div>
    <aside class="history-drawer" :class="{ open }" aria-label="Practice history">
      <div class="drawer-head">
        <div>
          <p>History</p>
          <h2>历史记录</h2>
        </div>
        <button class="close-button" type="button" title="关闭" @click="$emit('close')">×</button>
      </div>

      <HistoryFilters
        :filters="filters"
        :scenes="scenes"
        :word-books="wordBooks"
        :loading="isLoading"
        @update:filters="updateFilters"
        @search="loadHistory(1)"
        @reset="resetFilters"
      />

      <div v-if="errorMessage" class="history-error">{{ errorMessage }}</div>
      <div v-if="isLoading" class="history-loading">正在加载历史记录...</div>
      <div v-else-if="!localRecords.length" class="history-empty">暂无历史记录</div>
      <div v-else class="history-list">
        <HistoryCard
          v-for="record in localRecords"
          :key="record.record_id"
          :record="record"
          :expanded="expandedId === record.record_id"
          :deleting="deletingIds.has(record.record_id)"
          @toggle="toggleRecord(record.record_id)"
          @delete="deleteRecord(record.record_id)"
        />
      </div>

      <div class="history-pagination">
        <button type="button" :disabled="isLoading || page <= 1" @click="goPrevious">上一页</button>
        <span>第 {{ page }} / {{ totalPages }} 页 · 共 {{ total }} 条</span>
        <button type="button" :disabled="isLoading || page >= totalPages" @click="goNext">下一页</button>
      </div>
    </aside>
  </Teleport>
</template>
