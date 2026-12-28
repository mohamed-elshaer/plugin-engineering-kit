export async function borrowBook(bookId) {
  const response = await fetch('/loans', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ book_id: bookId })
  })
  const result = await response.json()
  if (!response.ok) throw new Error(result.error)
  return result.loan_id
}
