## Level 175: Custom AppArmor Profiles

AppArmor profile format:
```
profile myapp flags=(attach_disconnected) {
  #include <abstractions/base>
  file,           # base file access
  deny /etc/** w, # deny writes to /etc
  /tmp/** rw,     # allow tmp access
  network tcp,    # allow TCP
}
```

Reload: `apparmor_parser -r /etc/apparmor.d/myapp`. Check status: `aa-status`. Apply to pods via annotation.