function getReadableErrorMessage(errorData, fallback = "Something went wrong. Please try again.") {
    if (!errorData) return fallback;
    if (typeof errorData === "string") return errorData;
    if (Array.isArray(errorData)) {
        return errorData
            .map(item => getReadableErrorMessage(item, ""))
            .filter(Boolean)
            .join(", ") || fallback;
    }
    if (typeof errorData === "object") {
        if (Array.isArray(errorData.detail)) {
            return errorData.detail.map(item => {
                if (typeof item === "string") return item;
                if (item && typeof item === "object") {
                    const message = item.msg || item.message;
                    const location = Array.isArray(item.loc) ? item.loc.filter(Boolean).join(" -> ") : "";
                    if (message && location) return `${location}: ${message}`;
                    return message || JSON.stringify(item);
                }
                return String(item);
            }).join(", ");
        }
        if (typeof errorData.detail === "string") return errorData.detail;
        if (typeof errorData.message === "string") return errorData.message;
        if (typeof errorData.error === "string") return errorData.error;
        if (errorData.error && typeof errorData.error === "object") return getReadableErrorMessage(errorData.error, fallback);
        try { return JSON.stringify(errorData); } catch { return fallback; }
    }
    return String(errorData);
}

const testCases = [
    {
        detail: [
            {
                type: "value_error",
                loc: ["body", "email"],
                msg: "value is not a valid email address"
            }
        ]
    },
    {
        detail: "Email already registered"
    },
    {
        message: "Network error"
    },
    {
        error: {
            detail: "Nested detail error"
        }
    }
];

testCases.forEach(tc => {
    console.log(getReadableErrorMessage(tc));
});
