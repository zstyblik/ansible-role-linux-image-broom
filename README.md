# Ansible role linux-image-broom

Ansible role keeps only N versions of package linux-image installed. Note that
package with current running kernel version and "meta" package is always kept.

## Requirements

There are no extra requirements.

## Role Variables

```
# Name of package(s) we're looking for.
linux_image_broom_packages:
  - linux-image
# How many package versions to retain.
linux_image_broom_retain: 1
```

## Dependencies

There are no extra dependencies.

## Example Playbook

Including an example of how to use your role (for instance, with variables passed in as parameters) is always nice for users too:

```
- hosts: servers
  roles:
     - { role: zstyblik.linux_image_broom }
```

## License

MIT
