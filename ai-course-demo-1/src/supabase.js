import { createClient } from '@supabase/supabase-js'

const url = import.meta.env.VITE_SUPABASE_URL
const key = import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY

// Only the publishable key belongs in a website: visitors can see it.
// Anything else, such as a secret key, is not used.
const isConfigured = Boolean(url && key?.startsWith('sb_publishable_'))
const supabase = isConfigured ? createClient(url, key) : null

// Reads the FAQs. The database itself decides which rows visitors may see.
export async function loadFaqs() {
  if (!supabase) {
    throw new Error('Add your Supabase publishable key to .env.local')
  }

  const { data, error } = await supabase
    .from('faq_entries')
    .select('id, question, answer')
    .order('id')
    .abortSignal(AbortSignal.timeout(10000))

  if (error) throw new Error(error.message)
  return data
}
