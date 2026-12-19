hostname
pcs status --full | grep -E '^ *\* (broadcast|fax|td_fax|weather|ftpmain)'
