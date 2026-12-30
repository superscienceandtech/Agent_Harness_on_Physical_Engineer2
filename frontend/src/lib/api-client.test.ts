import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApiClient } from "./api-client";

const BASE_URL = "https://api.example.test/v1";

describe("createApiClient", () => {
  let mockFetch: ReturnType<typeof vi.fn>;

  beforeEach(() => {
    mockFetch = vi.fn();
    vi.stubGlobal("fetch", mockFetch);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("returns parsed JSON from a successful response", async () => {
    mockFetch.mockResolvedValue(
      new Response(JSON.stringify({ id: "exp-1", status: "completed" }), {
        status: 200,
      }),
    );

    const client = createApiClient(BASE_URL);
    const result = await client.requestJson<{ id: string; status: string }>(
      "experiments",
      { method: "GET" },
    );

    expect(result).toEqual({ id: "exp-1", status: "completed" });
  });

  it("resolves request paths relative to the configured base URL", async () => {
    mockFetch.mockResolvedValue(
      new Response(JSON.stringify({ ok: true }), { status: 200 }),
    );

    const client = createApiClient(BASE_URL);
    await client.requestJson("experiments", { method: "GET" });

    const request = mockFetch.mock.calls[0][0] as Request;
    expect(request.url).toBe(`${BASE_URL}/experiments`);
  });

  it("sets JSON headers and serializes the request body", async () => {
    mockFetch.mockResolvedValue(
      new Response(JSON.stringify({ id: "exp-1" }), { status: 201 }),
    );

    const client = createApiClient(BASE_URL);
    await client.requestJson("experiments", {
      method: "POST",
      headers: { "X-Request-ID": "test-123" },
      body: { name: "Demo experiment" },
    });

    const request = mockFetch.mock.calls[0][0] as Request;

    expect(request.method).toBe("POST");
    expect(request.headers.get("Accept")).toBe("application/json");
    expect(request.headers.get("Content-Type")).toBe("application/json");
    expect(request.headers.get("X-Request-ID")).toBe("test-123");
    expect(await request.text()).toBe(
      JSON.stringify({ name: "Demo experiment" }),
    );
  });

  it("returns undefined for a 204 response", async () => {
    mockFetch.mockResolvedValue(new Response(null, { status: 204 }));

    const client = createApiClient(BASE_URL);
    const result = await client.requestJson("experiments/exp-1", {
      method: "DELETE",
    });

    expect(result).toBeUndefined();
  });

  it("classifies unsuccessful HTTP responses", async () => {
    mockFetch.mockResolvedValue(
      new Response("Unavailable", { status: 503 }),
    );

    const client = createApiClient(BASE_URL);

    await expect(
      client.requestJson("experiments", { method: "GET" }),
    ).rejects.toMatchObject({
      name: "ApiClientError",
      kind: "http",
      status: 503,
    });
  });

  it("classifies fetch failures as network errors", async () => {
    mockFetch.mockRejectedValue(new Error("Connection refused"));

    const client = createApiClient(BASE_URL);

    await expect(
      client.requestJson("experiments", { method: "GET" }),
    ).rejects.toMatchObject({
      name: "ApiClientError",
      kind: "network",
    });
  });

  it("classifies invalid JSON responses", async () => {
    mockFetch.mockResolvedValue(
      new Response("not valid JSON", { status: 200 }),
    );

    const client = createApiClient(BASE_URL);

    await expect(
      client.requestJson("experiments", { method: "GET" }),
    ).rejects.toMatchObject({
      name: "ApiClientError",
      kind: "invalid-response",
    });
  });

  it("classifies response body read failures as network errors", async () => {
    const response = new Response("temporary body");

    vi.spyOn(response, "text").mockRejectedValue(
      new Error("Body read failed"),
    );

    mockFetch.mockResolvedValue(response);

    const client = createApiClient(BASE_URL);

    await expect(
      client.requestJson("experiments", { method: "GET" }),
    ).rejects.toMatchObject({
      name: "ApiClientError",
      kind: "network",
    });
  });

  it("preserves abort errors when reading the response body", async () => {
    const controller = new AbortController();
    const response = new Response("temporary body");
    const abortError = new DOMException("Request aborted", "AbortError");

    vi.spyOn(response, "text").mockImplementation(async () => {
      controller.abort();
      throw abortError;
    });

    mockFetch.mockResolvedValue(response);

    const client = createApiClient(BASE_URL);

    await expect(
      client.requestJson("experiments", {
        method: "GET",
        signal: controller.signal,
      }),
    ).rejects.toBe(abortError);
  });

  it("preserves abort errors", async () => {
    const controller = new AbortController();
    controller.abort();

    const abortError = new DOMException("Request aborted", "AbortError");
    mockFetch.mockRejectedValue(abortError);

    const client = createApiClient(BASE_URL);

    await expect(
      client.requestJson("experiments", {
        method: "GET",
        signal: controller.signal,
      }),
    ).rejects.toBe(abortError);
  });

  it("rejects invalid base URLs", () => {
    expect(() => createApiClient("/api")).toThrow(TypeError);
    expect(() => createApiClient("ftp://api.example.test")).toThrow(
      TypeError,
    );

    expect(() =>
      createApiClient("https://user:password@api.example.test"),
    ).toThrow(TypeError);
  });

  it("rejects request paths that escape the configured base URL", async () => {
    const client = createApiClient(BASE_URL);

    await expect(
      client.requestJson("../admin", { method: "GET" }),
    ).rejects.toMatchObject({
      name: "ApiClientError",
      kind: "request",
    });

    await expect(
      client.requestJson("https://evil.example/data", { method: "GET" }),
    ).rejects.toMatchObject({
      name: "ApiClientError",
      kind: "request",
    });

    expect(mockFetch).not.toHaveBeenCalled();
  });

  it("classifies request preparation failures", async () => {
    const client = createApiClient(BASE_URL);

    await expect(
      client.requestJson("experiments", {
        method: "POST",
        body: () => undefined,
      }),
    ).rejects.toMatchObject({
      name: "ApiClientError",
      kind: "request",
    });

    expect(mockFetch).not.toHaveBeenCalled();
  });

  it("sends a dummy API key in the authorization header", async () => {
    const dummyApiKey = "ple_test_dummy_key_for_unit_test";

    expect(dummyApiKey).toBeTruthy();

    mockFetch.mockResolvedValue(
      new Response(JSON.stringify({ ok: true }), { status: 200 }),
    );

    const client = createApiClient(BASE_URL);

    await client.requestJson("mock-test", {
      method: "GET",
      headers: {
        Authorization: `Bearer ${dummyApiKey}`,
      },
    });

    const request = mockFetch.mock.calls[0][0] as Request;

    expect(request.headers.get("Authorization")).toBe(
      `Bearer ${dummyApiKey}`,
    );
  });
});
