import { z } from "zod";

export const StudentRSVPsSchema = z.array(
    z.object({
        id: z.number(),
        title: z.string(),
        category: z.string(),
        date: z.string(),
        time: z.string(),
        location: z.string()
    })
);

export const RSVPAccountSchema = z.object({
    username: z.string(),
    email: z.string().email()
});

export const EventRSVPsSchema = z.array(
    z.object({
        id: z.number(),
        title: z.string(),
        category: z.string(),
        date: z.string(),
        time: z.string(),
        rsvps: z.array(RSVPAccountSchema)
    })
);

export type StudentRSVPs = z.infer<typeof StudentRSVPsSchema>;
export type EventRSVPs = z.infer<typeof EventRSVPsSchema>;