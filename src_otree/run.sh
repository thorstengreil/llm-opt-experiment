#!/bin/bash
source venv/bin/activate
export OTREE_PRODUCTION=0 
otree devserver "$@"