export function deliver(events, send) {
  const sent = new Set()
  for (const event of events) {
    if (sent.has(event.id)) continue
    send(event)
    sent.add(event.id)
  }
}
