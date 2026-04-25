import axios from 'axios'

const http = axios.create({
    baseURL: 'http://api.s4kura.cc',
    timeout: 6000000,
});

export default http;