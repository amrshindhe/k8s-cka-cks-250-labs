## Level 99: App Fails to Write to Read-Only Volume

readOnly volumes are useful for config files and secrets that should not be modified. But for data directories, caches, and databases, volumes must be writable. Always match the readOnly setting to the actual access pattern of the application.