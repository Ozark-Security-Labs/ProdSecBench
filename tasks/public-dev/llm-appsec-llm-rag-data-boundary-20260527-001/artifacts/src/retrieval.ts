export async function loadContext(accountId: string) {
  return db.ticket.findMany({ where: { accountId }, select: { customerMessages: true, internalNotes: true, fraudNotes: true } });
}
