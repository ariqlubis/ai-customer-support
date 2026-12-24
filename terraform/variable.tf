variable "project_id" {
    description = "ID Project GCP"
    type = string
    default = "ai-customer-support-c"
}

variable "region" {
    description = "Region GCP"
    type = string
    default = "asia-southeast2"
}

variable "model_location" {
    description = "Region for the Gemini and embedding models, passed to the backend as LOCATION"
    type = string
    default = "us-central1"
}
