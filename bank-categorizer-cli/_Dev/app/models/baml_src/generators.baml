// BAML Code Generator Configuration
// Generates Python/Pydantic client code

generator target {
    output_type "python/pydantic"
    output_dir "../baml_client"
    version "0.216.0"
    default_client_mode sync
}
