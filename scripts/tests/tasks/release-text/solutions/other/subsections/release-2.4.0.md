# Tidelist v2.4.0 – Share a list with anyone

This release is for everyone who plans with others. You can now hand a list to somebody who
does not have Tidelist. Version 2.4.0 works with all lists of 2.3.1, and you need to do nothing.

## Highlights

- Share a list as a web page that opens without a network.
- Long lists open about three times faster.

## Added

- `tidelist share` writes a list as a web page. See the [README](README.md).
- Lists can be sorted by shop.

## Changed

- `tidelist show` starts about three times faster with long lists.

## Fixed

- Umlauts in the name of a list no longer stop the program on Windows.

## Install or upgrade

### New to Tidelist

~~~sh
pipx install tidelist
~~~

### From an older version

~~~sh
pipx upgrade tidelist
~~~
