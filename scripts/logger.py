#!/usr/bin/python3
# -*- coding: UTF-8 -*-
import sys

class Logger:
    def __init__(self, filename):
        self.filename = filename
        self.__file = None

    def __open(self, flg):
        self.__file = open(self.filename, flg)

    def __close(self):
        self.__file.close()

    def write(self, logdata):
        try:
            self.__open("a")
            self.__file.write(logdata)
            self.__close()
        except Exception as err:  # CORRIGIDO: Exception as err
            print(err)
            sys.exit()
    
    def read(self, line=0):
        try:
            log = ""
            self.__open("r")
            if line <= 0:
                log = self.__file.read()
            else:
                for x in range(line): 
                    log = log + self.__file.readline()
            self.__close()
            return log
        except Exception as err:  # CORRIGIDO: Exception as err
            print(err)
            sys.exit()