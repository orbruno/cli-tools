// BAML LLM Client Configuration
// Using Google Gemini

client<llm> GeminiFlash {
    provider google-ai
    options {
        model "gemini-2.0-flash-exp"
        api_key env.GOOGLE_API_KEY
    }
}

client<llm> GeminiPro {
    provider google-ai
    retry_policy Exponential
    options {
        model "gemini-1.5-pro"
        api_key env.GOOGLE_API_KEY
    }
}

// Retry policies
retry_policy Constant {
    max_retries 3
    strategy {
        type constant_delay
        delay_ms 500
    }
}

retry_policy Exponential {
    max_retries 3
    strategy {
        type exponential_backoff
        delay_ms 500
        multiplier 2
        max_delay_ms 10000
    }
}
