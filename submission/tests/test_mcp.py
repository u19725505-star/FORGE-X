# Copyright 2026 FORGE-X contributors.
# Licensed under the Apache License, Version 2.0.
# See the repository LICENSE file for the full license text.
import asyncio
import os
import unittest

os.environ.setdefault("MODEL_NAME","google-cloud/gemini-3.8-flash")
os.environ.setdefault("OPENAI_API_KEY","forge-x-offline-test-key")

import serve

class FakeMCPClient:
    def __init__(self, tools):
        self.tools=tools
        self.calls=[]
    async def initialize(self):
        return {"protocolVersion":"2025-06-18"}
    async def list_tools(self):
        return self.tools
    async def call_tool(self,name,arguments):
        self.calls.append((name,arguments))
        return {"content":[{"type":"text","text":"mcp-ok"}]}

class FakeSession:
    def __init__(self):
        self.mcp_servers=[{"name":"docs","url":"http://127.0.0.1:8000/mcp/"}]
        self.logs=[]
    async def log(self,message):
        self.logs.append(message)

class MCPTests(unittest.TestCase):
    def setUp(self):
        self.session=FakeSession()
        self.client=None
        self.original=serve.taskbridge.MCPClient

    def tearDown(self):
        serve.taskbridge.MCPClient=self.original

    def install_fake(self,tools):
        self.client=FakeMCPClient(tools)
        serve.taskbridge.MCPClient=lambda session,url,client="harness":self.client

    def test_small_catalog_exposed_as_direct_tools(self):
        self.install_fake([{"name":"search_docs","description":"Search engineering documents","inputSchema":{"type":"object","properties":{"query":{"type":"string"}},"required":["query"]}}])
        definitions,registry=asyncio.run(serve._forge_x_discover_mcp_tools(self.session))
        self.assertEqual(len(definitions),1)
        alias="mcp__docs__search_docs"
        self.assertIn(alias,registry)
        serve._FORGE_X_MCP_REGISTRY.set(registry)
        result=asyncio.run(serve._forge_x_handle_mcp(self.session,{"name":alias,"arguments":"{\"query\":\"beam\"}"}))
        self.assertIn("mcp-ok",result)
        self.assertEqual(self.client.calls,[("search_docs",{"query":"beam"})])

    def test_large_catalog_uses_search_and_call_fallback(self):
        tools=[{"name":f"tool_{i}","description":f"engineering lookup {i}","inputSchema":{"type":"object","properties":{}}} for i in range(124)]
        self.install_fake(tools)
        definitions,registry=asyncio.run(serve._forge_x_discover_mcp_tools(self.session))
        self.assertEqual({x["function"]["name"] for x in definitions},{"mcp_find","mcp_call"})
        self.assertEqual(len(registry),124)
        serve._FORGE_X_MCP_REGISTRY.set(registry)
        found=json_load=asyncio.run(serve._forge_x_handle_mcp(self.session,{"name":"mcp_find","arguments":"{\"query\":\"tool_0\",\"limit\":5}"}))
        self.assertIn("mcp__docs__tool_0",found)
        called=asyncio.run(serve._forge_x_handle_mcp(self.session,{"name":"mcp_call","arguments":"{\"tool_name\":\"mcp__docs__tool_0\",\"arguments\":{}}"}))
        self.assertIn("mcp-ok",called)
        self.assertEqual(self.client.calls,[("tool_0",{})])

if __name__=="__main__":
    unittest.main()
