import { Router } from "express";
import { db } from "../db";
import { requireUser } from "../middleware/auth";

export const invoiceRouter = Router();

invoiceRouter.use(requireUser);

invoiceRouter.get("/api/invoices/:id", async (req, res) => {
  const invoice = await db.invoice.findFirst({
    where: {
      id: req.params.id,
    },
  });

  if (!invoice) {
    return res.status(404).json({ error: "invoice not found" });
  }

  return res.json({
    id: invoice.id,
    tenantId: invoice.tenantId,
    status: invoice.status,
    totalCents: invoice.totalCents,
    customerEmail: invoice.customerEmail,
  });
});
