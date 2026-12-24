// Everything in this file is made up.

export const welcomeMessage =
  'Namaste! I am the Sahaay demo helper. Ask me about tracking, returns or your delivery address.'

export const fallbackReply =
  'Sorry, I only know a few sample answers. Try one of the common questions on this page.'

// Backup FAQs, shown only when Supabase cannot be reached.
export const sampleFaqs = [
  {
    id: 'tracking',
    question: 'Where is my order?',
    answer:
      'Sample order DEMO-1024 has left our pretend warehouse and should arrive in 2 days.',
  },
  {
    id: 'returns',
    question: 'How do I return an item?',
    answer:
      'In this demo shop, you can return unused items within 14 days of delivery.',
  },
  {
    id: 'address',
    question: 'Can I change my delivery address?',
    answer:
      'Yes. In this demo shop, you can change the address until the order is shipped.',
  },
  {
    id: 'refunds',
    question: 'How long do refunds take?',
    answer:
      'In this demo shop, refunds arrive within 5 days after we receive your returned item.',
  },
  {
    id: 'exchange',
    question: 'Can I exchange an item for another size?',
    answer:
      'Yes. In this demo shop, size exchanges are free within 14 days of delivery, as long as the new size is in stock.',
  },
]
