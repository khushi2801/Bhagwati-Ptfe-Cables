$server = Start-Process -FilePath "py" -ArgumentList "server.py" -WorkingDirectory "$PSScriptRoot" -PassThru
Start-Sleep -Seconds 2

try {
    # Test GET index.html
    $res = Invoke-WebRequest -Uri "http://localhost:8000/" -UseBasicParsing
    Write-Output "HTTP GET Status: $($res.StatusCode), Content-Length: $($res.Content.Length)"

    # Test POST enquiry
    $body = @{
        name = "Khushi"
        company = "Industrial Test Corp"
        email = "test@example.com"
        phone = "9876543210"
        product = "PTFE Insulated Wires"
        message = "Testing quotation enquiry system."
    } | ConvertTo-Json

    $postRes = Invoke-RestMethod -Uri "http://localhost:8000/api/enquiries" -Method Post -Body $body -ContentType "application/json"
    Write-Output "POST Response: $($postRes | ConvertTo-Json -Compress)"

    # Check saved json
    $json = Get-Content "$PSScriptRoot\enquiries.json" -Raw
    Write-Output "Saved Enquiries File Contents:"
    Write-Output $json
} finally {
    if ($server -and !$server.HasExited) {
        Stop-Process -Id $server.Id -Force
        Write-Output "Stopped test server process."
    }
}
