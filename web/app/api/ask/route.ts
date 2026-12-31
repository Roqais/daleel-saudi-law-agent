const BACKEND_URL = process.env.BACKEND_URL ?? "http://127.0.0.1:8000";

export async function POST(request: Request) {
    try {
        const response = await fetch(`${BACKEND_URL}/ask`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: await request.text(),
        });
        return Response.json(await response.json(), { status: response.status });
    } catch {
        return Response.json({ error: "The Agent is not available" }, { status: 500 });
    }
}